import logging
from typing import TypedDict

from langchain_core.documents import Document
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from MODULO_02.Bloque_26.construir_prompt import formatear_contexto


CORREO = "ana.perez@example.com"
PREGUNTA = f"¿Cuál es la política de devoluciones? Mi correo es {CORREO}"

logger = logging.getLogger("servicio")
DOCUMENTOS_DEMO = [
    Document(
        page_content="Las devoluciones se aceptan durante 30 días desde la compra.",
        metadata={"fuente": "politica_devoluciones.md"},
    )
]


def ejecutar_servicio(pregunta: str) -> tuple[str, list[str]]:
    """Demuestra formato de contexto y cita; sustituir por el servicio real."""
    contexto, citas = formatear_contexto(DOCUMENTOS_DEMO)
    logger.info("consulta recibida", extra={"pregunta_len": len(pregunta)})
    if not contexto:
        return "", list(citas.values())

    referencias = " ".join(
        f"[{numero}] {fuente}" for numero, fuente in citas.items()
    )
    respuesta = f"Puedes devolver un producto en 30 días. {referencias}"
    fuentes = list(citas.values())
    return respuesta, fuentes


class EstadoSupervision(TypedDict):
    huella_nueva: str
    aprobado: bool


def crear_supervision():
    """Construye el grafo de demostración con pausa y reanudación."""

    def supervisar(estado: EstadoSupervision) -> dict[str, bool]:
        decision = interrupt(
            {
                "motivo": "aprobar despliegue",
                "huella_propuesta": estado["huella_nueva"],
            }
        )
        return {"aprobado": bool(decision)}

    grafo = StateGraph(EstadoSupervision)
    grafo.add_node("supervisar", supervisar)
    grafo.add_edge(START, "supervisar")
    grafo.add_edge("supervisar", END)
    app = grafo.compile(checkpointer=InMemorySaver())
    entrada = {"huella_nueva": "abc123", "aprobado": False}
    return app, entrada


def test_1_pipeline_sin_excepciones():
    respuesta, _ = ejecutar_servicio(PREGUNTA)
    assert respuesta.strip(), "el servicio devolvió una respuesta vacía"


def test_2_respuesta_cita_fuente():
    respuesta, fuentes = ejecutar_servicio(PREGUNTA)
    assert fuentes, "el servicio no devolvió ninguna fuente"
    assert any(fuente in respuesta for fuente in fuentes), (
        "la respuesta no menciona su fuente"
    )


def test_3_logs_sin_contenido_crudo(caplog):
    with caplog.at_level(logging.DEBUG):
        ejecutar_servicio(PREGUNTA)

    texto_logs = " ".join(
        registro.getMessage() + " " + str(registro.__dict__)
        for registro in caplog.records
    )
    assert CORREO not in texto_logs, "un dato sensible aparece en los logs"
    assert PREGUNTA not in texto_logs, "la consulta completa aparece en los logs"


def test_4_supervision_pausa_y_reanuda():
    app, entrada = crear_supervision()
    config = {"configurable": {"thread_id": "test-gate2"}}

    pausado = app.invoke(entrada, config=config)
    assert "__interrupt__" in pausado, (
        "el grafo no se detuvo en el punto de supervisión"
    )

    final = app.invoke(Command(resume=True), config=config)
    assert "__interrupt__" not in final, "el grafo sigue pausado después de reanudar"
    assert final["aprobado"] is True, "la decisión no quedó registrada"
