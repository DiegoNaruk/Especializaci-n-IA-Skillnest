"""Matriz de práctica del caso Friendly Flete."""

from typing import Literal, NotRequired, TypedDict


class Peticion(TypedDict):
    metodo: Literal["GET", "POST"]
    ruta: str
    json: NotRequired[dict[str, str]]


class Esperado(TypedDict):
    estado: int
    contiene: list[str]
    fuentes: NotRequired[list[str]]
    no_contiene: NotRequired[list[str]]
    campos: NotRequired[dict[str, object]]
    campos_requeridos: NotRequired[list[str]]


class Hallazgo(TypedDict):
    clasificacion: Literal["defecto", "expectativa", "limitacion", "entorno"]
    decision: str


class Escenario(TypedDict):
    id: str
    tipo: Literal["valido", "invalido", "borde"]
    escenario: str
    peticion: Peticion
    esperado: Esperado
    cubre: list[str]
    hallazgo: NotRequired[Hallazgo]


MATRIZ: list[Escenario] = [
    {
        "id": "MP-01", "tipo": "valido", "escenario": "cotización del tramo cubierto",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {
            "consulta": "Cotiza un flete de carga liviana desde Talagante a San Bernardo",
        }},
        "esperado": {
            "estado": 200, "contiene": ["28000"], "fuentes": ["tarifario_fletes_ligeros"],
            "campos_requeridos": ["respuesta", "tarifa_desglosada", "condiciones"],
            "campos": {"tarifa_desglosada": {"tarifa_base_clp": 28000, "recargos_clp": 0, "total_clp": 28000}},
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-03", "CA-04 (tarifa)"],
    },
    {
        "id": "MP-02", "tipo": "valido", "escenario": "orden simulada existente",
        "peticion": {"metodo": "GET", "ruta": "/envios/FF-001"},
        "esperado": {"estado": 200, "contiene": ["pendiente", "FF-001"]},
        "cubre": ["RF-03", "CA-04 (orden)"],
    },
    {
        "id": "MP-03", "tipo": "valido", "escenario": "cotización sin destino",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {
            "consulta": "Cotiza un flete de carga liviana desde Talagante",
        }},
        "esperado": {
            "estado": 200, "contiene": ["Falta indicar el destino"], "fuentes": [],
            "campos": {"tarifa_desglosada": None},
        },
        "cubre": ["RF-01", "CA-02"],
    },
    {
        "id": "MP-04", "tipo": "invalido", "escenario": "consulta vacía",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {"consulta": ""}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "consulta"]},
        "cubre": ["RF-01", "contrato de entrada"],
    },
    {
        "id": "MP-05", "tipo": "invalido", "escenario": "identificador mal formado",
        "peticion": {"metodo": "GET", "ruta": "/envios/ABC"},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "pedido_id"]},
        "cubre": ["RF-03", "contrato de entrada"],
    },
    {
        "id": "MP-06", "tipo": "borde", "escenario": "consulta de 500 caracteres",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {"consulta": "a" * 500}},
        "esperado": {"estado": 200, "contiene": ["No encuentro"], "fuentes": []},
        "cubre": ["RF-01", "contrato de entrada"],
    },
    {
        "id": "MP-07", "tipo": "borde", "escenario": "tilde descompuesta en el tipo de carga",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {
            "consulta": "Cotiza un flete de carga livia\u0301na desde Talagante a San Bernardo",
        }},
        "esperado": {"estado": 200, "contiene": ["28000"], "fuentes": ["tarifario_fletes_ligeros"]},
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-03"],
    },
    {
        "id": "MP-08", "tipo": "borde", "escenario": "negación de una cotización",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {
            "consulta": "No quiero cotizar un flete de carga liviana desde Talagante a San Bernardo. ¿Venden cajas?",
        }},
        "esperado": {
            "estado": 200, "contiene": ["No encuentro"], "fuentes": [], "no_contiene": ["28000"],
            "campos": {"tarifa_desglosada": None},
        },
        "cubre": ["RF-01"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "Las reglas no interpretan la negación; no usar la respuesta como cotización solicitada.",
        },
    },
    {
        "id": "MP-09", "tipo": "borde", "escenario": "identificador con espacio final",
        "peticion": {"metodo": "GET", "ruta": "/envios/FF-001%20"},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "pedido_id"]},
        "cubre": ["RF-03", "contrato de entrada"],
        "hallazgo": {
            "clasificacion": "expectativa",
            "decision": "El identificador en la ruta no admite espacios; se corrigió el estado esperado a 422.",
        },
    },
    {
        "id": "MP-10", "tipo": "borde", "escenario": "consulta de tarifa con un sinónimo",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {
            "consulta": "¿Cuál es el valor de un flete de carga liviana desde Talagante a San Bernardo?",
        }},
        "esperado": {
            "estado": 200, "contiene": ["28000"], "fuentes": ["tarifario_fletes_ligeros"],
            "campos": {"tarifa_desglosada": {"tarifa_base_clp": 28000, "recargos_clp": 0, "total_clp": 28000}},
        },
        "cubre": ["RF-01", "RF-02"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "La palabra valor no activa la regla de tarifa; revisar la interpretación antes de usarla.",
        },
    },
]
