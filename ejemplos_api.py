"""Peticiones sintéticas que se ejecutan al generar la referencia de la API."""

from typing import Literal, NotRequired, TypedDict


class Ejemplo(TypedDict):
    id: str
    titulo: str
    metodo: Literal["GET", "POST"]
    ruta: str
    estado_esperado: int
    json: NotRequired[dict[str, str]]
    escenario: NotRequired[Literal["modelo_no_disponible", "fallo_inyectado"]]


EJEMPLOS: list[Ejemplo] = [
    {"id": "E-01", "titulo": "Servicio listo", "metodo": "GET", "ruta": "/salud", "estado_esperado": 200},
    {
        "id": "E-02", "titulo": "Motor no disponible en salud", "metodo": "GET", "ruta": "/salud",
        "estado_esperado": 503, "escenario": "modelo_no_disponible",
    },
    {
        "id": "E-03", "titulo": "Cotización del tramo cubierto", "metodo": "POST", "ruta": "/consulta",
        "json": {"consulta": "Cotiza un flete de carga liviana desde Talagante a San Bernardo"},
        "estado_esperado": 200,
    },
    {
        "id": "E-04", "titulo": "Consulta legítima sin información", "metodo": "POST", "ruta": "/consulta",
        "json": {"consulta": "¿Venden cajas de cartón?"}, "estado_esperado": 200,
    },
    {
        "id": "E-05", "titulo": "Falta el campo consulta", "metodo": "POST", "ruta": "/consulta",
        "json": {"question": "Cotiza un flete"}, "estado_esperado": 422,
    },
    {
        "id": "E-06", "titulo": "Motor no disponible al consultar", "metodo": "POST", "ruta": "/consulta",
        "json": {"consulta": "Cotiza un flete"}, "estado_esperado": 503, "escenario": "modelo_no_disponible",
    },
    {
        "id": "E-07", "titulo": "Error interno provocado en el ejemplo", "metodo": "POST", "ruta": "/consulta",
        "json": {"consulta": "Cotiza un flete"}, "estado_esperado": 500, "escenario": "fallo_inyectado",
    },
    {
        "id": "E-08", "titulo": "Envío simulado existente", "metodo": "GET",
        "ruta": "/envios/FF-001", "estado_esperado": 200,
    },
    {
        "id": "E-09", "titulo": "Envío simulado inexistente", "metodo": "GET",
        "ruta": "/envios/FF-999", "estado_esperado": 404,
    },
    {
        "id": "E-10", "titulo": "Identificador mal formado", "metodo": "GET",
        "ruta": "/envios/1001", "estado_esperado": 422,
    },
]
