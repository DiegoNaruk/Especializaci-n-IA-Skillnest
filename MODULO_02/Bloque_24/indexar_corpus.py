from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

corpus = [
    Document(
        page_content=(
            "El agente de fletes evalúa la consulta del usuario y decide si usar "
            "cotizar_flete o consultar_disponibilidad_flete según su docstring y "
            "esquema Pydantic, respondiendo sin herramientas ante preguntas generales."
        ),
        metadata={"fuente": "agente_fletes", "tema": "enrutamiento"},
    ),
    Document(
        page_content=(
            "La tarifa estimada de un flete se calcula con un cargo base más el producto "
            "de la distancia en kilómetros por la tarifa por kilómetro según el tipo de "
            "vehículo: camioneta, furgón o camión 3/4 hasta 7 toneladas."
        ),
        metadata={"fuente": "tarifas_flete", "tema": "calculo_costo"},
    ),
    Document(
        page_content=(
            "Cada herramienta captura internamente errores de validación, comunas sin "
            "cobertura o exceso de peso respecto al límite del vehículo y devuelve un "
            "mensaje descriptivo en texto para que el agente siga razonando."
        ),
        metadata={"fuente": "manejo_errores", "tema": "resiliencia"},
    ),
    Document(
        page_content=(
            "Las acciones de alto riesgo con impacto económico u operativo, como "
            "confirmar o despachar un flete, requieren aprobación humana previa antes "
            "de ejecutarse."
        ),
        metadata={"fuente": "limites_autonomia", "tema": "supervision_humana"},
    ),
    Document(
        page_content=(
            "Cada interacción del agente se guarda en trazas_agente.jsonl con timestamp, "
            "session_id, entrada, acciones ejecutadas con sus argumentos y observaciones, "
            "y la respuesta final normalizada."
        ),
        metadata={"fuente": "observabilidad", "tema": "trazas"},
    ),
    Document(
        page_content=(
            "La validación del agente verifica intermediate_steps en pruebas manuales "
            "y con pytest para confirmar la herramienta elegida y comprobar que las "
            "preguntas generales no invoquen herramientas."
        ),
        metadata={"fuente": "pruebas", "tema": "validacion"},
    ),
]

splitter = RecursiveCharacterTextSplitter(
    chunk_size=220,
    chunk_overlap=35,
    separators=["\n\n", "\n", ". ", " ", ""],
)
chunks = splitter.split_documents(corpus)

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="vectorstore/",
)

print(f"Indexados {len(chunks)} chunks en vectorstore/")