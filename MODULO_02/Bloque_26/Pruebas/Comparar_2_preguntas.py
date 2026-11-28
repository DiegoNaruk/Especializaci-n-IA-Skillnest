import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from construir_prompt import construir_prompt

prompt_tarifas, citas_tarifas = construir_prompt(
    "¿Cómo se calcula la tarifa de un flete según distancia y peso?",
    persist_directory="vectorstore/",
    k=3,
)

prompt_trazas, citas_trazas = construir_prompt(
    "¿Dónde se guardan las trazas y qué se registra de cada interacción?",
    persist_directory="vectorstore/",
    k=3,
)

print("Citas pregunta 1:", citas_tarifas)
print("Citas pregunta 2:", citas_trazas)
assert prompt_tarifas != prompt_trazas