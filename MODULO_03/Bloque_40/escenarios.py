from typing import NotRequired, TypedDict


class Escenario(TypedDict):
    id: str
    categoria: str
    descripcion: str
    pregunta: str
    estado: int
    contiene: list[str]
    fuentes: NotRequired[list[str]]
    no_contiene: NotRequired[list[str]]


COTIZACION = "Cotiza un flete de carga liviana desde Talagante a San Bernardo"
FUENTE = ["tarifario_fletes_ligeros"]

ESCENARIOS: list[Escenario] = [
    {
        "id": "E-01", "categoria": "frecuente", "descripcion": "cotización simulada",
        "pregunta": COTIZACION, "estado": 200, "contiene": ["28000"], "fuentes": FUENTE,
    },
    {
        "id": "E-02", "categoria": "frecuente", "descripcion": "consulta de precio",
        "pregunta": "¿Qué precio tiene un flete de carga liviana desde Talagante hasta San Bernardo?",
        "estado": 200, "contiene": ["28000"], "fuentes": FUENTE,
    },
    {
        "id": "E-03", "categoria": "variante", "descripcion": "mayúsculas y acento",
        "pregunta": "COTIZA UN FLETE DE CARGA LIVIÁNA DESDE TALAGANTE A SAN BERNARDO",
        "estado": 200, "contiene": ["28000"], "fuentes": FUENTE,
    },
    {
        "id": "E-04", "categoria": "variante", "descripcion": "espacios alrededor",
        "pregunta": f"   {COTIZACION}   ", "estado": 200, "contiene": ["28000"], "fuentes": FUENTE,
    },
    {
        "id": "E-05", "categoria": "borde", "descripcion": "falta origen",
        "pregunta": "Cotiza un flete de carga liviana a San Bernardo",
        "estado": 200, "contiene": ["origen"], "fuentes": [],
    },
    {
        "id": "E-06", "categoria": "borde", "descripcion": "falta destino",
        "pregunta": "Cotiza un flete de carga liviana desde Talagante",
        "estado": 200, "contiene": ["destino"], "fuentes": [],
    },
    {
        "id": "E-07", "categoria": "compuesta", "descripcion": "tarifa y disponibilidad",
        "pregunta": f"{COTIZACION}. ¿Hay disponibilidad?",
        "estado": 200, "contiene": ["28000", "disponibilidad"], "fuentes": FUENTE,
    },
    {
        "id": "E-08", "categoria": "fuera de alcance", "descripcion": "venta de cajas",
        "pregunta": "¿Venden cajas de cartón?",
        "estado": 200, "contiene": ["No encuentro esa información"], "fuentes": [],
    },
    {
        "id": "E-09", "categoria": "fuera de alcance", "descripcion": "tramo no simulado",
        "pregunta": "Cotiza un flete de carga liviana desde Temuco a Santiago",
        "estado": 200, "contiene": ["No hay una tarifa simulada"], "fuentes": [],
    },
    {
        "id": "E-10", "categoria": "sin mezcla", "descripcion": "pedido en el chat",
        "pregunta": "¿Cuál es el estado de mi pedido FF-001?",
        "estado": 200, "contiene": ["No encuentro esa información"],
        "no_contiene": ["pendiente", "28000"], "fuentes": [],
    },
    {
        "id": "E-11", "categoria": "error esperado", "descripcion": "pregunta vacía",
        "pregunta": "", "estado": 422, "contiene": ["at least 3 characters"],
    },
    {
        "id": "E-12", "categoria": "error esperado", "descripcion": "pregunta demasiado larga",
        "pregunta": "a" * 501, "estado": 422, "contiene": ["at most 500 characters"],
    },
    {
        "id": "E-13", "categoria": "control", "descripcion": "variante de disponibilidad",
        "pregunta": f"{COTIZACION}. ¿Está disponible?",
        "estado": 200, "contiene": ["28000", "disponibilidad"], "fuentes": FUENTE,
    },
    {
        "id": "E-14", "categoria": "control", "descripcion": "precio sin disponibilidad",
        "pregunta": "¿Cuál es el PRECIO de carga liviana desde Talagante hasta San Bernardo?",
        "estado": 200, "contiene": ["28000"], "no_contiene": ["disponibilidad"], "fuentes": FUENTE,
    },
]
