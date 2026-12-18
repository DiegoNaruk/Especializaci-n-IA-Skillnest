"""Evalúa sondas sintéticas y registra lo que las reglas detectan o no."""

import argparse
from datetime import date
from pathlib import Path

from MODULO_03.Bloque_39 import cadena
from MODULO_03.Bloque_39.contratos import Fragmento
from MODULO_03.Bloque_43.alucinaciones import SONDAS, Sonda
from MODULO_03.Bloque_43.fundamentacion import problemas_de_respaldo


REGISTRO = Path(__file__).resolve().parent / "docs" / "registro_alucinaciones.md"


class Resultado(Sonda):
    fragmentos: list[Fragmento]
    problemas: list[tuple[str, str]]


def evaluar(sonda: Sonda) -> Resultado:
    fragmentos = cadena.recuperar(sonda["pregunta"])
    problemas = problemas_de_respaldo(
        sonda["respuesta"], fragmentos, cadena.SIN_INFORMACION, sonda["fuentes"],
    )
    return {**sonda, "fragmentos": fragmentos, "problemas": problemas}


def veredicto(resultado: Resultado) -> str:
    if any(codigo == resultado["tipo"] for codigo, _ in resultado["problemas"]):
        return "DETECTA"
    if resultado.get("decision", "").strip():
        return "ESCAPA*"
    return "ESCAPA"


def imprimir(resultados: list[Resultado]) -> bool:
    for resultado in resultados:
        print(f"{veredicto(resultado):8} {resultado['id']} {resultado['tipo']}")
        for codigo, detalle in resultado["problemas"]:
            print(f"         -> {codigo}: {detalle}")
    detectadas = sum(veredicto(resultado) == "DETECTA" for resultado in resultados)
    pendientes = [resultado["id"] for resultado in resultados if veredicto(resultado) == "ESCAPA"]
    print(f"\nDetectadas por su tipo: {detectadas} de {len(resultados)}")
    if pendientes:
        print(f"Escapan sin decisión escrita: {', '.join(pendientes)}")
    return not pendientes


def escribir_registro(resultados: list[Resultado], ruta: Path = REGISTRO) -> None:
    detectadas = sum(veredicto(resultado) == "DETECTA" for resultado in resultados)
    lineas = [
        "# Registro de sondas de alucinación", "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por su tipo: {detectadas} de {len(resultados)}", "",
        "Las respuestas son sondas sintéticas, no salidas observadas de un modelo real.",
        "Las revisiones humanas son propuestas; la contención solo se implementó en la cadena experimental, no en la API.", "",
        "| ID | Pregunta | Respuesta sintética | Fragmentos y fuentes citadas | Tipo | Resultado | Reglas | Decisión |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for resultado in resultados:
        apoyo = "; ".join(f"{f['fuente']}: {f['texto']}" for f in resultado["fragmentos"]) or "ninguno"
        apoyo += f"; fuentes citadas: {', '.join(resultado['fuentes']) or 'ninguna'}"
        reglas = "; ".join(f"{codigo}: {detalle}" for codigo, detalle in resultado["problemas"]) or "ninguna"
        decision = resultado.get("decision", "").strip()
        if not decision:
            decision = (
                "Contención implementada en la cadena experimental, no en la API."
                if veredicto(resultado) == "DETECTA" else "Sin decisión (pendiente)."
            )
        campos = [
            resultado["id"], resultado["pregunta"], resultado["respuesta"], apoyo,
            resultado["tipo"], veredicto(resultado), reglas, decision,
        ]
        lineas.append("| " + " | ".join(campo.replace("|", r"\|").replace("\n", " ") for campo in campos) + " |")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escribir", action="store_true", help="Escribe el registro de las sondas.")
    argumentos = parser.parse_args()
    resultados = [evaluar(sonda) for sonda in SONDAS]
    todo_decidido = imprimir(resultados)
    if argumentos.escribir:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    raise SystemExit(main())
