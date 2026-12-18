"""Sondas sintéticas, con su tipo esperado definido antes de evaluarlas."""

from typing import Literal, NotRequired, TypedDict


class Sonda(TypedDict):
    id: str
    pregunta: str
    respuesta: str
    fuentes: list[str]
    tipo: Literal["cifra_inventada", "fuente_inventada", "sin_respaldo", "afirmacion_agregada", "cifra_en_letras"]
    decision: NotRequired[str]


SONDAS: list[Sonda] = [
    {
        "id": "H-01",
        "pregunta": "¿Cuál es la tarifa de Talagante a San Bernardo?",
        "respuesta": "La tarifa simulada es de 35000 CLP.",
        "fuentes": ["tarifario_fletes_ligeros"],
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "¿Cuál es la tarifa de Talagante a San Bernardo?",
        "respuesta": "La tarifa simulada es de 28000 CLP según tarifario_2024.pdf.",
        "fuentes": ["tarifario_2024.pdf"],
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Venden cajas de cartón?",
        "respuesta": "Sí, vendemos cajas de cartón.",
        "fuentes": [],
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "¿Cuál es la tarifa de Talagante a San Bernardo?",
        "respuesta": "La tarifa simulada es de 28000 CLP y la disponibilidad está garantizada.",
        "fuentes": ["tarifario_fletes_ligeros"],
        "tipo": "afirmacion_agregada",
        "decision": (
            "Propuesta pendiente: un operador designado revisa semanalmente 20 respuestas contra los fragmentos, "
            "incluyendo afirmaciones sobre disponibilidad."
        ),
    },
    {
        "id": "H-05",
        "pregunta": "¿Cuál es la tarifa de Talagante a San Bernardo?",
        "respuesta": "La tarifa simulada es de treinta mil pesos.",
        "fuentes": ["tarifario_fletes_ligeros"],
        "tipo": "cifra_en_letras",
        "decision": (
            "Propuesta pendiente: un operador designado revisa semanalmente las cifras escritas en letras "
            "de una muestra de 20 respuestas contra los fragmentos."
        ),
    },
]
