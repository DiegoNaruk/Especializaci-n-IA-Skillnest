"""Genera el registro de la prueba de transferencia a partir de sus datos reales."""

import argparse
import hashlib
import json
from pathlib import Path

import transferencia as t


REGISTRO = Path(__file__).resolve().parent / "docs" / "prueba_transferencia.md"


def huella() -> str:
    datos = {
        "lector": t.LECTOR,
        "meta": t.META,
        "pasadas": t.PASADAS,
        "observaciones": t.OBSERVACIONES,
    }
    texto = json.dumps(datos, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def cumple(pasada: t.Pasada) -> bool:
    return (
        pasada["llego_a_respuesta"]
        and pasada["minutos"] <= t.META["minutos"]
        and pasada["preguntas_al_autor"] <= t.META["preguntas"]
    )


def celda(valor: object) -> str:
    return str(valor).replace("|", r"\|").replace("\n", " ")


def documento() -> str:
    lineas = [
        "# Prueba de transferencia", "",
        "Estado: " + ("sesiones registradas" if t.PASADAS else "pendiente; aún no hay sesión con un lector independiente"),
        f"Lector: {t.LECTOR or 'pendiente'}",
        f"Meta: primera respuesta en {t.META['minutos']} minutos o menos y como máximo {t.META['preguntas']} preguntas.",
        f"Huella del registro: {huella()}", "",
        "## Preparación", "",
        "Antes de invitar al lector, guarda los cambios en Git, comprueba la referencia y ejecuta la prueba en frío.",
        "El lector usa solo el README y la referencia; el autor observa sin ayudar. "
        "Tras dos minutos sin avance, puede permitir una pregunta, que se registra.", "",
        "Cronometra desde que clona y pide estas tareas en orden:", "",
        "1. Arrancar la API y obtener `estado: ok` en `/salud`.",
        "2. Consultar la tarifa del tramo cubierto y reconocer su fuente simulada.",
        "3. Consultar el estado de un pedido existente.",
        "4. Provocar un error y explicar el resultado.",
        "5. Formular dos preguntas propias y valorar las respuestas.", "",
        "Registra las observaciones reales en `transferencia.py`; después regenera este archivo. "
        "Repite la sesión con la documentación corregida y, si es posible, con otra persona.", "",
        "Para cada pasada registra fecha ISO, revisión probada, minutos hasta la primera respuesta, "
        "preguntas al autor y si llegó a una respuesta. Cada observación debe indicar la pasada, "
        "el momento, lo ocurrido, si preguntó, la causa, el arreglo y su estado.",
        "Las causas son documentación, entorno, expectativa o producto. Para las tres primeras, "
        "indica archivo y frase que comprueban el arreglo; para producto, una referencia `LIM-xx` "
        "y el estado `declarada`. Una sesión real puede no tener observaciones.", "",
        "## Pasadas", "",
        "| Pasada | Fecha | Revisión probada | Minutos | Llegó a respuesta | Preguntas | Resultado |",
        "|---|---|---|---|---|---|---|",
    ]
    for pasada in t.PASADAS:
        valores = (
            pasada["numero"], pasada["fecha"], pasada["revision"], pasada["minutos"],
            "sí" if pasada["llego_a_respuesta"] else "no",
            pasada["preguntas_al_autor"], "cumple" if cumple(pasada) else "no cumple",
        )
        lineas.append("| " + " | ".join(celda(valor) for valor in valores) + " |")
    if not t.PASADAS:
        lineas.extend(["", "No hay pasadas registradas."])
    lineas.extend([
        "", "## Observaciones", "",
        "| ID | Pasada | Momento | Qué pasó | Preguntó | Causa | Arreglo o decisión | Evidencia o referencia | Estado |",
        "|---|---|---|---|---|---|---|---|---|",
    ])
    for observacion in t.OBSERVACIONES:
        valores = (
            observacion["id"], observacion["pasada"], observacion["momento"], observacion["que_paso"],
            "sí" if observacion["pregunto"] else "no", observacion["causa"],
            observacion["arreglo"],
            observacion.get("ref", "") if observacion["causa"] == "producto"
            else " — ".join(observacion.get("verificacion", ())),
            observacion["estado"],
        )
        lineas.append("| " + " | ".join(celda(valor) for valor in valores) + " |")
    if not t.OBSERVACIONES:
        lineas.extend(["", "No hay observaciones registradas."])
    return "\n".join(lineas) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escribir", action="store_true", help="Escribe el registro Markdown.")
    argumentos = parser.parse_args()
    if not t.PASADAS:
        print("Prueba pendiente: no hay pasadas registradas.")
    for pasada in t.PASADAS:
        resultado = "cumple" if cumple(pasada) else "no cumple"
        print(f"Pasada {pasada['numero']}: {pasada['minutos']} min, "
              f"{pasada['preguntas_al_autor']} preguntas, {resultado}")
    print(f"{len(t.OBSERVACIONES)} observaciones registradas")
    if argumentos.escribir:
        REGISTRO.parent.mkdir(parents=True, exist_ok=True)
        REGISTRO.write_text(documento(), encoding="utf-8")
        print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
