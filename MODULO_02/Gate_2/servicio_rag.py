"""Servicio RAG local de referencia para integrar y verificar el Gate 2."""

import hashlib
import json
import logging
import time
import uuid
from pathlib import Path
from typing import TypedDict

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake import FakeListLLM
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from MODULO_02.Bloque_31.logging_rag import (
    filtrar_documentos_sospechosos,
    trace_id_var,
)


INDICE_DIR = Path(__file__).resolve().parent / "indice_gate2"
NOMBRE_COLECCION = "gate2"
EMBEDDINGS = DeterministicFakeEmbedding(size=768)
CORPUS = [
    Document(
        page_content="Politica de devoluciones: 30 dias desde la compra.",
        metadata={"fuente": "manual.pdf"},
    ),
    Document(
        page_content="Politica de envios: 5 dias habiles a todo el pais.",
        metadata={"fuente": "manual.pdf"},
    ),
]
PLANTILLA_PROMPT = (
    "Responde usando solo el contexto y cita la fuente. "
    "Si el contexto no alcanza, dilo en vez de inventar.\n\n"
    "Contexto:\n{contexto}\n\nPregunta: {pregunta}"
)
VERSION_PROMPT = hashlib.sha256(PLANTILLA_PROMPT.encode("utf-8")).hexdigest()[:12]
RESPUESTA_SIN_CONTEXTO = (
    "No tengo informacion suficiente y verificada para responder esto."
)
TOKENS_ENTRADA_SIMULADOS = 180
TOKENS_SALIDA_SIMULADOS = 22

logger = logging.getLogger("servicio_rag_gate2")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
logger.propagate = False


def _id_documento(documento: Document, posicion: int) -> str:
    fuente = documento.metadata.get("fuente")
    if not fuente:
        raise ValueError("Cada documento debe incluir metadata['fuente'].")
    identidad = f"{fuente}\0{posicion}".encode("utf-8")
    return hashlib.sha256(identidad).hexdigest()


def cargar_indice(
    persist_directory: str | Path = INDICE_DIR,
    corpus: list[Document] = CORPUS,
    embeddings=None,
) -> tuple[Chroma, str]:
    """Crea o actualiza solo los documentos que cambiaron."""
    if not corpus:
        raise ValueError("El corpus no puede estar vacío.")

    persist_path = Path(persist_directory)
    persist_path.mkdir(parents=True, exist_ok=True)
    vectorstore = Chroma(
        collection_name=NOMBRE_COLECCION,
        embedding_function=embeddings or EMBEDDINGS,
        persist_directory=str(persist_path),
    )
    almacenados = vectorstore.get(include=["documents", "metadatas"])
    existentes = {
        identificador: (contenido, metadata or {})
        for identificador, contenido, metadata in zip(
            almacenados["ids"],
            almacenados["documents"],
            almacenados["metadatas"],
        )
    }

    deseados = {
        _id_documento(documento, posicion): documento
        for posicion, documento in enumerate(corpus)
    }
    agregar = []
    agregar_ids = []
    actualizar = []
    actualizar_ids = []

    for identificador, documento in deseados.items():
        actual = existentes.get(identificador)
        if actual is None:
            agregar.append(documento)
            agregar_ids.append(identificador)
        elif actual != (documento.page_content, documento.metadata):
            actualizar.append(documento)
            actualizar_ids.append(identificador)

    eliminar_ids = sorted(set(existentes) - set(deseados))
    if eliminar_ids:
        vectorstore.delete(ids=eliminar_ids)
    if actualizar:
        vectorstore.update_documents(ids=actualizar_ids, documents=actualizar)
    if agregar:
        vectorstore.add_documents(documents=agregar, ids=agregar_ids)

    if not existentes:
        estado = "indice_creado"
    elif agregar or actualizar or eliminar_ids:
        estado = "indice_actualizado"
    else:
        estado = "indice_reutilizado"
    return vectorstore, estado


def _registrar_evento(
    auditoria: list[dict],
    nombre: str,
    **campos,
) -> None:
    registro = {
        "evento": nombre,
        "trace_id": trace_id_var.get(),
        **campos,
    }
    logger.info(json.dumps(registro, ensure_ascii=False))
    auditoria.append(registro)


def responder(pregunta: str, vectorstore: Chroma, estado_indice: str, llm) -> dict:
    """Recupera, filtra, cita y responde; nunca consulta el LLM sin contexto confiable."""
    if not isinstance(pregunta, str) or not pregunta.strip():
        raise ValueError("La pregunta debe ser una cadena no vacía.")

    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8])
    auditoria = []
    inicio_total = time.perf_counter()
    try:
        _registrar_evento(
            auditoria,
            "consulta_recibida",
            pregunta_len=len(pregunta),
            prompt_version=VERSION_PROMPT,
        )
        _registrar_evento(auditoria, estado_indice)

        inicio = time.perf_counter()
        documentos = vectorstore.as_retriever(search_kwargs={"k": 2}).invoke(pregunta)
        latencia_recuperacion_ms = (time.perf_counter() - inicio) * 1000
        _registrar_evento(auditoria, "documentos_recuperados", n=len(documentos))

        inicio = time.perf_counter()
        limpios, descartados = filtrar_documentos_sospechosos(documentos)
        latencia_filtro_ms = (time.perf_counter() - inicio) * 1000
        if descartados:
            _registrar_evento(auditoria, "documentos_descartados", n=len(descartados))

        if not limpios:
            _registrar_evento(
                auditoria,
                "sin_contexto_confiable",
                n_recuperados=len(documentos),
                n_descartados=len(descartados),
            )
            _registrar_evento(
                auditoria,
                "latencia_pipeline",
                recuperacion_ms=round(latencia_recuperacion_ms, 2),
                filtro_ms=round(latencia_filtro_ms, 2),
                generacion_ms=0.0,
                total_ms=round((time.perf_counter() - inicio_total) * 1000, 2),
                simulada=True,
            )
            return {
                "trace_id": trace_id_var.get(),
                "respuesta": RESPUESTA_SIN_CONTEXTO,
                "fuentes": [],
                "version_prompt": VERSION_PROMPT,
                "simulado": True,
                "auditoria": auditoria,
            }

        fuentes = sorted(
            {
                documento.metadata["fuente"]
                for documento in limpios
                if documento.metadata.get("fuente")
            }
        )
        if not fuentes:
            raise ValueError("Los documentos recuperados no tienen una fuente citable.")

        contexto = "\n\n".join(
            f"[{documento.metadata['fuente']}] {documento.page_content}"
            for documento in limpios
        )
        prompt = PLANTILLA_PROMPT.format(contexto=contexto, pregunta=pregunta)
        inicio = time.perf_counter()
        texto = llm.invoke(prompt)
        latencia_generacion_ms = (time.perf_counter() - inicio) * 1000
        if not isinstance(texto, str) or not texto.strip():
            raise RuntimeError("El modelo devolvió una respuesta vacía.")
        if not any(fuente in texto for fuente in fuentes):
            raise RuntimeError("La respuesta no cita ninguna fuente recuperada.")

        _registrar_evento(
            auditoria,
            "consumo_llm",
            input_tokens=TOKENS_ENTRADA_SIMULADOS,
            output_tokens=TOKENS_SALIDA_SIMULADOS,
            costo_usd=None,
            simulada=True,
        )
        _registrar_evento(
            auditoria,
            "latencia_pipeline",
            recuperacion_ms=round(latencia_recuperacion_ms, 2),
            filtro_ms=round(latencia_filtro_ms, 2),
            generacion_ms=round(latencia_generacion_ms, 2),
            total_ms=round((time.perf_counter() - inicio_total) * 1000, 2),
            simulada=True,
        )
        return {
            "trace_id": trace_id_var.get(),
            "respuesta": texto,
            "fuentes": fuentes,
            "version_prompt": VERSION_PROMPT,
            "simulado": True,
            "auditoria": auditoria,
        }
    finally:
        trace_id_var.reset(token)


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool


def crear_grafo_supervision():
    def supervisar(estado: EstadoDespliegue) -> dict[str, bool]:
        decision = interrupt(
            {
                "motivo": "aprobar despliegue de una version de prompt",
                "huella_propuesta": estado["huella_nueva"],
            }
        )
        return {"aprobado": bool(decision)}

    def aplicar(estado: EstadoDespliegue) -> dict:
        return {}

    grafo = StateGraph(EstadoDespliegue)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    return grafo.compile(checkpointer=InMemorySaver())


def main() -> None:
    vectorstore, estado_indice = cargar_indice()
    llm = FakeListLLM(
        responses=[
            "Segun el manual.pdf, la politica de devoluciones permite 30 dias."
        ]
    )
    respuesta = responder(
        "cual es la politica de devoluciones",
        vectorstore,
        estado_indice,
        llm,
    )
    print("--- respuesta completa del servicio simulado ---")
    print(json.dumps(respuesta, ensure_ascii=False, indent=2))
    assert respuesta["fuentes"], "la respuesta debe citar al menos una fuente"

    print("--- punto de supervision humana ---")
    app = crear_grafo_supervision()
    config = {"configurable": {"thread_id": "gate2-despliegue-1"}}
    entrada = {"huella_nueva": VERSION_PROMPT, "aprobado": False}
    pausado = app.invoke(entrada, config=config)
    assert "__interrupt__" in pausado, "el grafo debe pausar para revisión"
    final = app.invoke(Command(resume=True), config=config)
    assert final["aprobado"] is True, "la aprobación debe reanudarse"
    print("supervisión: pausa y reanudación aprobadas")
    print("Proceso terminado sin errores.")


if __name__ == "__main__":
    main()
