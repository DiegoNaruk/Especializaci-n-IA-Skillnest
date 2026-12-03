"""Comprueba el entorno local del servicio Gate 2 sin revelar credenciales."""

import argparse
from importlib.metadata import PackageNotFoundError, version
import os
from pathlib import Path
import sys


GATE_DIR = Path(__file__).resolve().parent
MODULO_DIR = GATE_DIR.parent
PAQUETES = (
    "langchain-core",
    "langchain-chroma",
    "langgraph",
    "python-dotenv",
)
VALORES_DE_EJEMPLO = {"tu_clave_api_aqui", "your_api_key_here"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--require-api-key",
        action="store_true",
        help="exige una clave para validar una integración con el modelo real",
    )
    args = parser.parse_args()

    problemas = []
    print("Python:", sys.version.split()[0])
    if sys.version_info < (3, 10):
        problemas.append("usar Python 3.10 o superior")

    for paquete in PAQUETES:
        try:
            print(f"{paquete}: {version(paquete)}")
        except PackageNotFoundError:
            print(f"{paquete}: NO instalado")
            problemas.append(f"instalar {paquete}")

    try:
        from dotenv import load_dotenv

        load_dotenv(MODULO_DIR / ".env")
    except ImportError:
        pass

    clave = os.getenv("GEMINI_API_KEY") or os.getenv("AI_API_KEY_GENAI")
    if clave and clave.strip().lower() not in VALORES_DE_EJEMPLO:
        print("Clave de API: definida")
    elif args.require_api_key:
        print("Clave de API: FALTA")
        problemas.append("definir GEMINI_API_KEY o AI_API_KEY_GENAI")
    else:
        print("Clave de API: no requerida por el servicio simulado")

    indice = GATE_DIR / "indice_gate2"
    if indice.is_dir() and any(indice.iterdir()):
        print(f"Índice persistido en {indice.name}/: disponible")
    else:
        print(f"Índice persistido en {indice.name}/: FALTA")
        problemas.append("ejecutar MODULO_02.Gate_2.servicio_rag para indexar")

    if problemas:
        print("Pendiente: " + "; ".join(problemas))
        return 1

    print("Entorno listo para la corrida final")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
