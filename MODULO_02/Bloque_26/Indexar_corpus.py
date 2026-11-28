from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

documentos_fuente = [
    (
        "enrutamiento_agente.md",
        "El agente de fletes evalúa la consulta del usuario y decide si usar "
        "cotizar_flete o consultar_disponibilidad_flete según su docstring y "
        "esquema Pydantic, respondiendo sin herramientas ante preguntas generales.",
    ),
    (
        "tarifas_flete.md",
        "La tarifa estimada de un flete se calcula con un cargo base más el producto "
        "de la distancia en kilómetros por la tarifa por kilómetro según el tipo de "
        "vehículo: camioneta, furgón o camión 3/4 hasta 7 toneladas.",
    ),
    (
        "manejo_errores.md",
        "Cada herramienta captura internamente errores de validación, comunas sin "
        "cobertura o exceso de peso respecto al límite del vehículo y devuelve un "
        "mensaje descriptivo en texto para que el agente siga razonando.",
    ),
    (
        "limites_autonomia.md",
        "Las acciones de alto riesgo con impacto económico u operativo, como "
        "confirmar o despachar un flete, requieren aprobación humana previa antes "
        "de ejecutarse.",
    ),
    (
        "trazas_observabilidad.md",
        "Cada interacción del agente se guarda en trazas_agente.jsonl con timestamp, "
        "session_id, entrada, acciones ejecutadas con sus argumentos y observaciones, "
        "y la respuesta final normalizada.",
    ),
    (
        "validacion_pruebas.md",
        "La validación del agente verifica intermediate_steps en pruebas manuales "
        "y con pytest para confirmar la herramienta elegida y comprobar que las "
        "preguntas generales no invoquen herramientas.",
    ),
]

splitter = RecursiveCharacterTextSplitter(
    chunk_size=200,
    chunk_overlap=30,
    separators=["\n\n", "\n", ". ", " ", ""],
)

chunks = []
ids = []

for doc_idx, (fuente, texto) in enumerate(documentos_fuente):
    partes = splitter.create_documents([texto], metadatas=[{"fuente": fuente}])
    for chunk_idx, chunk in enumerate(partes):
        chunks.append(chunk)
        ids.append(f"doc{doc_idx}_chunk{chunk_idx}")

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    ids=ids,
    persist_directory="vectorstore/",
)

print(f"Reindexados {len(chunks)} chunks en vectorstore/, ahora con metadata e ids")