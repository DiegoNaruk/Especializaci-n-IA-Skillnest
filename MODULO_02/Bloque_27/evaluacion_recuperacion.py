from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

casos_evaluacion = [
    {
        "pregunta": "¿Cómo decide el agente qué herramienta usar en una consulta de flete?",
        "ids_relevantes": {"doc0_chunk0"},
    },
    {
        "pregunta": "¿Cómo se calcula la tarifa estimada según distancia y tipo de vehículo?",
        "ids_relevantes": {"doc1_chunk0"},
    },
    {
        "pregunta": "¿Qué vehículos están cubiertos en la estimación de tarifas?",
        "ids_relevantes": {"doc1_chunk0"},
    },
    {
        "pregunta": "¿Cómo maneja cada herramienta los errores o exceso de peso de la carga?",
        "ids_relevantes": {"doc2_chunk0"},
    },
    {
        "pregunta": "¿Cuándo se exige aprobación humana previa para una acción del agente?",
        "ids_relevantes": {"doc3_chunk0"},
    },
    {
        "pregunta": "¿Qué campos se guardan en trazas_agente.jsonl por cada interacción?",
        "ids_relevantes": {"doc4_chunk0"},
    },
    {
        "pregunta": "¿Qué revisa la validación con intermediate_steps y pytest?",
        "ids_relevantes": {"doc5_chunk0"},
    },
    {
        "pregunta": "¿Qué hace el agente ante una pregunta general que no requiere herramientas?",
        "ids_relevantes": {"doc0_chunk0", "doc5_chunk0"},
    },
]

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
vectorstore = Chroma(persist_directory="vectorstore/", embedding_function=embeddings)
print(vectorstore.get()["ids"])