from contextlib import contextmanager
import time

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

tiempos = {}


@contextmanager
def medir(etapa):
    inicio = time.perf_counter()
    yield
    tiempos[etapa] = time.perf_counter() - inicio


def aprox_tokens(texto):
    """Aproximacion habitual para espanol/ingles: ~4 caracteres por token."""
    return len(texto) // 4


def calcular_costo(tokens_entrada, tokens_salida, tarifa_entrada_x1000, tarifa_salida_x1000):
    costo_entrada = (tokens_entrada / 1000) * tarifa_entrada_x1000
    costo_salida = (tokens_salida / 1000) * tarifa_salida_x1000
    return costo_entrada + costo_salida


if __name__ == "__main__":
    # Tarifa oficial publicada para gemini-3.5-flash-lite (USD por 1M tokens -> convertido a 1K tokens)
    # Input: $0.30 / 1M = $0.0003 / 1K | Output: $2.50 / 1M = $0.0025 / 1K
    TARIFA_ENTRADA_X1000 = 0.30 / 1000
    TARIFA_SALIDA_X1000 = 2.50 / 1000

    pregunta = "¿Cómo se calcula la tarifa estimada de un flete según distancia y peso?"

    # 1) Medición de latencia sobre tu índice persistido en vectorstore/
    # (Si aún no corriste indexar_corpus.py, puedes cambiar a DeterministicFakeEmbedding para prueba local)
    usar_embeddings_reales = True

    if usar_embeddings_reales:
        embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
        vectorstore = Chroma(persist_directory="vectorstore/", embedding_function=embeddings)
    else:
        embeddings = DeterministicFakeEmbedding(size=16)
        vectorstore = Chroma.from_texts(
            [
                "La tarifa estimada de un flete se calcula con un cargo base más distancia por tarifa km.",
                "Cada herramienta captura errores de validación y exceso de peso sin romper el flujo.",
                "Las acciones de alto riesgo como despachar un flete requieren aprobación humana previa.",
            ],
            embedding=embeddings,
            collection_name="demo_costos_flete",
        )

    tiempos.clear()
    with medir("embed_query"):
        _ = embeddings.embed_query(pregunta)

    with medir("busqueda_vectorial"):
        chunks_recuperados = vectorstore.similarity_search(pregunta, k=3)

    for etapa, segundos in tiempos.items():
        print(f"{etapa}: {segundos * 1000:.2f} ms")
    print(f"total medido: {sum(tiempos.values()) * 1000:.2f} ms\n")

    # 2) Armado de prompt RAG con los chunks recuperados
    PROMPT_TEMPLATE = """Responde la pregunta usando SOLO el contexto de abajo. Cita la \
fuente de cada afirmacion con su numero entre corchetes, como [1]. Si el contexto no \
alcanza para responder, dilo explicitamente en vez de inventar.

Contexto:
{contexto}

Pregunta: {pregunta}

Respuesta:"""

    contexto = "\n\n".join(
        f"[{i}] {doc.page_content}" for i, doc in enumerate(chunks_recuperados, start=1)
    )
    prompt_con_rag = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)

    print("pregunta sola:")
    print("  caracteres:", len(pregunta))
    print("  tokens aprox:", aprox_tokens(pregunta))
    print()
    print("prompt RAG completo (con contexto de 3 chunks):")
    print("  caracteres:", len(prompt_con_rag))
    print("  tokens aprox:", aprox_tokens(prompt_con_rag))
    print()
    print("factor de crecimiento:", round(len(prompt_con_rag) / len(pregunta), 1), "x\n")

    # 3) Cálculo de costos con gemini-3.5-flash-lite
    tokens_salida_estimados = 60
    tokens_sin_rag = aprox_tokens(pregunta)
    tokens_con_rag = aprox_tokens(prompt_con_rag)

    costo_sin_rag = calcular_costo(
        tokens_sin_rag, tokens_salida_estimados, TARIFA_ENTRADA_X1000, TARIFA_SALIDA_X1000
    )
    costo_con_rag = calcular_costo(
        tokens_con_rag, tokens_salida_estimados, TARIFA_ENTRADA_X1000, TARIFA_SALIDA_X1000
    )

    print(f"costo sin RAG (USD): ${costo_sin_rag:.6f}")
    print(f"costo con RAG (USD): ${costo_con_rag:.6f}")
    print(f"aumento: {costo_con_rag / costo_sin_rag:.2f}x")
    print(f"costo estimado 1,000 consultas con RAG (USD): ${costo_con_rag * 1000:.4f}")