"""Datos observados durante la prueba de transferencia.

Completa los datos después de cada sesión real; no copies resultados de ejemplo.
Se puede usar una descripción anónima del lector.
"""

from typing import Literal, NotRequired, TypedDict


class Pasada(TypedDict):
    numero: int
    fecha: str
    revision: str
    minutos: float
    preguntas_al_autor: int
    llego_a_respuesta: bool


class Observacion(TypedDict):
    id: str
    pasada: int
    momento: str
    que_paso: str
    pregunto: bool
    causa: Literal["documentacion", "entorno", "expectativa", "producto"]
    arreglo: str
    estado: Literal["resuelta", "declarada"]
    verificacion: NotRequired[tuple[str, str]]
    ref: NotRequired[str]


LECTOR = ""
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")
PASADAS: list[Pasada] = []
OBSERVACIONES: list[Observacion] = []
