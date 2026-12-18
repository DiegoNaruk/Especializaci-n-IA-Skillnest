"""Reglas mecánicas para contrastar respuestas con fragmentos simulados."""

import re
from collections.abc import Sequence

from MODULO_03.Bloque_39.contratos import Fragmento


CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w-]+\.(?:pdf|docx?|txt|md)\b", re.IGNORECASE)


def problemas_de_respaldo(
    respuesta: str,
    fragmentos: Sequence[Fragmento],
    sin_informacion: str,
    fuentes_citadas: Sequence[str] = (),
) -> list[tuple[str, str]]:
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin ningún fragmento"))

    apoyo = " ".join(fragmento["texto"] for fragmento in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    documentos = DOCUMENTOS.findall(respuesta)
    sin_nombres = DOCUMENTOS.sub("", respuesta)
    for fuente in fuentes_citadas:
        if fuente:
            sin_nombres = re.sub(rf"(?<!\w){re.escape(fuente)}(?!\w)", "", sin_nombres)
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no está en el apoyo"))

    fuentes_apoyo = {fragmento["fuente"] for fragmento in fragmentos}
    for fuente in dict.fromkeys([*documentos, *fuentes_citadas]):
        if fuente not in fuentes_apoyo:
            problemas.append(("fuente_inventada", f"{fuente} no se recuperó"))
    return problemas
