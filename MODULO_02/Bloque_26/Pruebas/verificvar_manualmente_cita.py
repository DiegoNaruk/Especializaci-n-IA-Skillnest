import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from construir_prompt import construir_prompt
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", timeout=10)

prompt_valido, citas = construir_prompt(
    "¿Qué se necesita antes de confirmar o despachar un flete?",
    persist_directory="vectorstore/",
    k=3,
)

respuesta = llm.invoke(prompt_valido)
print("Respuesta:\n", respuesta.content)
print("\nMapa de citas:", citas)
print("Archivo asociado a [1]:", citas.get(1))