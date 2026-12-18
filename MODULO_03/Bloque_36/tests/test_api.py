import pytest
from fastapi.testclient import TestClient

from MODULO_03.Bloque_36.casos import CASOS, ejecutar_caso
from MODULO_03.Bloque_37.servicio import logica
from MODULO_03.Bloque_37.servicio.main import app


cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[caso["id"] for caso in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con {caso['contiene']!r}, "
        f"obtenido {estado}: {cuerpo[:200]}"
    )


def test_error_interno_no_expone_detalles(monkeypatch, caplog):
    def fallar(_consulta):
        raise RuntimeError("detalle interno confidencial")

    monkeypatch.setattr(logica, "responder", fallar)
    respuesta = cliente.post("/consulta", json={"consulta": "consulta válida"})
    assert respuesta.status_code == 500
    assert respuesta.json()["codigo"] == "error_interno"
    assert "detalle interno confidencial" not in respuesta.text
    assert "RuntimeError" in caplog.text
    assert "detalle interno confidencial" not in caplog.text


@pytest.mark.parametrize(
    ("consulta", "estado"),
    [("ab", 422), ("abc", 200), ("a" * 500, 200), ("a" * 501, 422), ("  abc  ", 200)],
)
def test_limites_de_longitud(consulta, estado):
    assert cliente.post("/consulta", json={"consulta": consulta}).status_code == estado


def test_metodo_no_permitido_conserva_cabecera_allow():
    respuesta = cliente.get("/consulta")
    assert respuesta.status_code == 405
    assert "POST" in respuesta.headers["allow"]


def test_documentacion_de_errores():
    rutas = cliente.get("/openapi.json").json()["paths"]
    assert {"422", "500"} <= rutas["/consulta"]["post"]["responses"].keys()
    assert {"404", "422", "500"} <= rutas["/envios/{pedido_id}"]["get"]["responses"].keys()
