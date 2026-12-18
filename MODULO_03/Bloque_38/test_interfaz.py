import httpx2
from fastapi.testclient import TestClient

from MODULO_03.Bloque_38.interfaz import app as interfaz


cliente = TestClient(interfaz.app)


def test_consulta_llega_a_la_api(monkeypatch):
    def responder(url, **opciones):
        assert url == "http://api:8000/consulta"
        assert opciones["json"] == {"consulta": "Cotiza un flete"}
        return httpx2.Response(
            200,
            json={"respuesta": "Tarifa simulada", "fuentes": ["tarifario"]},
            request=httpx2.Request("POST", url),
        )

    monkeypatch.setattr(interfaz.httpx2, "post", responder)
    respuesta = cliente.get("/preguntar", params={"texto": "Cotiza un flete"})
    assert respuesta.status_code == 200
    assert respuesta.json()["fuentes"] == ["tarifario"]


def test_api_no_disponible_devuelve_error_sin_detalles(monkeypatch):
    def fallar(*_args, **_kwargs):
        raise httpx2.ConnectError("detalle interno")

    monkeypatch.setattr(interfaz.httpx2, "post", fallar)
    respuesta = cliente.get("/preguntar", params={"texto": "Cotiza un flete"})
    assert respuesta.status_code == 502
    assert "detalle interno" not in respuesta.text


def test_respuesta_invalida_de_la_api_devuelve_502(monkeypatch):
    def responder(url, **_opciones):
        return httpx2.Response(200, json={"respuesta": "sin fuentes"}, request=httpx2.Request("POST", url))

    monkeypatch.setattr(interfaz.httpx2, "post", responder)
    assert cliente.get("/preguntar", params={"texto": "Cotiza un flete"}).status_code == 502


def test_motor_no_disponible_se_comunica_como_503(monkeypatch):
    def responder(url, **_opciones):
        return httpx2.Response(
            503, json={"codigo": "modelo_no_disponible", "mensaje": "detalle interno"},
            request=httpx2.Request("POST", url),
        )

    monkeypatch.setattr(interfaz.httpx2, "post", responder)
    respuesta = cliente.get("/preguntar", params={"texto": "Cotiza un flete"})
    assert respuesta.status_code == 503
    assert respuesta.json()["codigo"] == "modelo_no_disponible"
    assert "detalle interno" not in respuesta.text


def test_consulta_con_solo_espacios_no_llega_a_la_api():
    assert cliente.get("/preguntar", params={"texto": "   "}).status_code == 422
