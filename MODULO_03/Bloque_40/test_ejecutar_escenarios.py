import httpx2

from MODULO_03.Bloque_40.ejecutar_escenarios import correr, enviar, evaluar, firma
from MODULO_03.Bloque_40.escenarios import ESCENARIOS


def test_envia_por_interfaz_y_por_api_con_sus_contratos():
    recibidas = []

    def responder(request):
        recibidas.append(request)
        return httpx2.Response(200, json={"respuesta": "ok", "fuentes": []})

    with httpx2.Client(transport=httpx2.MockTransport(responder)) as cliente:
        enviar(cliente, "interfaz", "consulta de prueba")
        enviar(cliente, "api", "consulta de prueba")
    assert recibidas[0].method == "GET"
    assert recibidas[0].url.path == "/preguntar"
    assert recibidas[0].url.params["texto"] == "consulta de prueba"
    assert recibidas[1].method == "POST"
    assert recibidas[1].url.path == "/consulta"
    assert recibidas[1].read() == b'{"consulta":"consulta de prueba"}'


def test_compara_respuesta_visible_y_no_confunde_condiciones_con_respuesta():
    escenario = ESCENARIOS[6]
    respuesta = httpx2.Response(200, json={
        "respuesta": "Tarifa 28000 CLP.",
        "condiciones": "No confirma disponibilidad.",
        "fuentes": ["tarifario_fletes_ligeros"],
    })
    assert evaluar(escenario, respuesta) == ["falta 'disponibilidad'"]


def test_detecta_estado_texto_y_fuentes_incorrectas():
    respuesta = httpx2.Response(502, json={"respuesta": "sin tarifa", "fuentes": []})
    motivos = evaluar(ESCENARIOS[0], respuesta)
    assert any("estado 502" in motivo for motivo in motivos)
    assert any("falta '28000'" in motivo for motivo in motivos)
    assert any("fuentes" in motivo for motivo in motivos)


def test_respuesta_no_json_se_reporta():
    respuesta = httpx2.Response(200, content=b"respuesta invalida")
    assert evaluar(ESCENARIOS[0], respuesta) == ["la respuesta no es JSON válido"]


def test_error_de_validacion_se_compara_con_cuerpo():
    respuesta = httpx2.Response(422, json={"detail": "String should have at least 3 characters"})
    assert evaluar(ESCENARIOS[10], respuesta) == []


def test_sin_conexion_continua_con_todos_los_escenarios():
    def fallar(request):
        raise httpx2.ConnectError("sin conexión", request=request)

    with httpx2.Client(transport=httpx2.MockTransport(fallar)) as cliente:
        resultados = correr(cliente, "interfaz")
    assert len(resultados) == len(ESCENARIOS)
    assert all(resultado["estado"] == 0 for resultado in resultados)
    assert all("sin respuesta" in resultado["motivos"][0] for resultado in resultados)


def test_comparacion_repetida_incluye_cuerpo_pero_no_tiempo():
    primero = [{
        "id": "E-01", "categoria": "frecuente", "descripcion": "prueba",
        "estado": 200, "ms": 10, "motivos": [], "cuerpo": "uno",
    }]
    distinto_tiempo = [{**primero[0], "ms": 20}]
    distinto_cuerpo = [{**primero[0], "cuerpo": "dos"}]
    assert firma(primero) == firma(distinto_tiempo)
    assert firma(primero) != firma(distinto_cuerpo)
