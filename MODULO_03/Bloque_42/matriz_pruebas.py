"""Matriz propia de Friendly Flete, basada en la ficha y los contratos."""

from MODULO_03.Bloque_42.matriz_modelo import Escenario


MATRIZ: list[Escenario] = [
    {
        "id": "MP-01", "tipo": "valido", "escenario": "cotización en mayúsculas y con espacios exteriores",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {
            "consulta": "  COTIZA UN FLETE DE CARGA LIVIANA DESDE TALAGANTE A SAN BERNARDO  ",
        }},
        "esperado": {
            "estado": 200, "contiene": ["28000"], "fuentes": ["tarifario_fletes_ligeros"],
            "campos_requeridos": ["respuesta", "tarifa_desglosada", "condiciones"],
            "campos": {"tarifa_desglosada": {"tarifa_base_clp": 28000, "recargos_clp": 0, "total_clp": 28000}},
        },
        "cubre": ["RF-01", "RF-02", "RF-03", "CA-01", "CA-03", "CA-04"],
    },
    {
        "id": "MP-02", "tipo": "invalido", "escenario": "cuerpo sin el campo consulta",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "consulta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03", "tipo": "borde", "escenario": "consulta de 501 caracteres",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {"consulta": "a" * 501}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "consulta", "500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04", "tipo": "borde", "escenario": "orden bien formada que no existe",
        "peticion": {"metodo": "GET", "ruta": "/envios/FF-999"},
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-05", "tipo": "invalido", "escenario": "consulta compuesta solo de espacios",
        "peticion": {"metodo": "POST", "ruta": "/consulta", "json": {"consulta": "     "}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "consulta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-06", "tipo": "valido", "escenario": "orden simulada FF-001",
        "peticion": {"metodo": "GET", "ruta": "/envios/FF-001"},
        "esperado": {
            "estado": 200, "contiene": ["FF-001", "pendiente"],
            "campos": {"pedido_id": "FF-001", "estado": "pendiente", "simulado": True},
        },
        "cubre": ["RF-03", "CA-04"],
    },
]
