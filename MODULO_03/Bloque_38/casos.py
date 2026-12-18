LARGA = "a" * 600

CASOS = [
    {"id": "V-01", "descripcion": "cotizacion de carga liviana simulada",
     "metodo": "POST", "ruta": "/consulta",
     "json": {"consulta": "Cotiza un flete de carga liviana desde Talagante a San Bernardo"},
     "estado": 200, "contiene": "tarifario_fletes_ligeros"},
    {"id": "V-02", "descripcion": "consulta sin informacion disponible",
     "metodo": "POST", "ruta": "/consulta",
     "json": {"consulta": "Venden cajas de carton?"},
     "estado": 200, "contiene": '"fuentes":[]'},
    {"id": "V-03", "descripcion": "estado de una orden existente",
     "metodo": "GET", "ruta": "/envios/FF-001",
     "estado": 200, "contiene": "pendiente"},
    {"id": "V-04", "descripcion": "comprobacion de salud",
     "metodo": "GET", "ruta": "/salud",
     "estado": 200, "contiene": "ok"},
    {"id": "I-01", "descripcion": "falta el campo consulta",
     "metodo": "POST", "ruta": "/consulta", "json": {},
     "estado": 422, "contiene": "entrada_invalida"},
    {"id": "I-02", "descripcion": "pregunta vacia",
     "metodo": "POST", "ruta": "/consulta", "json": {"consulta": ""},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-03", "descripcion": "pregunta solo con espacios",
     "metodo": "POST", "ruta": "/consulta", "json": {"consulta": "   "},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-04", "descripcion": "pregunta de 600 caracteres",
     "metodo": "POST", "ruta": "/consulta", "json": {"consulta": LARGA},
     "estado": 422, "contiene": "at most 500 characters"},
    {"id": "I-05", "descripcion": "pregunta con tipo incorrecto",
     "metodo": "POST", "ruta": "/consulta", "json": {"consulta": 123},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-06", "descripcion": "cuerpo que no es JSON valido",
     "metodo": "POST", "ruta": "/consulta", "contenido": '{"consulta": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-07", "descripcion": "identificador de pedido mal formado",
     "metodo": "GET", "ruta": "/envios/ABC",
     "estado": 422, "contiene": "pedido_id"},
    {"id": "I-08", "descripcion": "pedido que no existe",
     "metodo": "GET", "ruta": "/envios/FF-999",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-09", "descripcion": "metodo no permitido",
     "metodo": "GET", "ruta": "/consulta",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-10", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
]

def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text