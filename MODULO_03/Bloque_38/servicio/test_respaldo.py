import pytest
from fastapi.testclient import TestClient

from MODULO_03.Bloque_38.servicio import respaldo
from MODULO_03.Bloque_38.servicio.esquemas import Respuesta
from MODULO_03.Bloque_38.servicio.main import app


CONSULTA = "Cotiza un flete de carga liviana desde Talagante a San Bernardo"
cliente = TestClient(app)


@pytest.fixture(autouse=True)
def entorno_controlado(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)


IMPLEMENTACIONES = [
    pytest.param(respaldo.MotorSimulado, id="simulado"),
    pytest.param(respaldo.MotorRespaldo, id="respaldo"),
    pytest.param(respaldo.MotorReal, id="real"),
]


@pytest.fixture
def motor(request: pytest.FixtureRequest) -> respaldo.Motor:
    clase = request.param
    if clase is respaldo.MotorReal:
        motivo = clase.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase("prueba") if clase is respaldo.MotorRespaldo else clase()


@pytest.mark.parametrize("motor", IMPLEMENTACIONES, indirect=True)
def test_contrato_de_respuesta(motor: respaldo.Motor):
    respuesta = motor.responder(CONSULTA)
    assert isinstance(respuesta, Respuesta)
    assert "28000" in respuesta.respuesta
    assert respuesta.fuentes == ["tarifario_fletes_ligeros"]


@pytest.mark.parametrize("motor", IMPLEMENTACIONES, indirect=True)
def test_contrato_sin_datos_no_inventa_respuesta(motor: respaldo.Motor):
    respuesta = motor.responder("¿Venden cajas?")
    assert "No encuentro" in respuesta.respuesta
    assert not respuesta.fuentes
    assert respuesta.tarifa_desglosada is None


@pytest.mark.parametrize("motor", IMPLEMENTACIONES, indirect=True)
def test_contrato_declara_el_motor(motor: respaldo.Motor):
    assert motor.nombre in {"simulado", "respaldo", "real"}


def test_simulado_por_defecto_y_con_permiso_sin_pedir_real(monkeypatch):
    assert respaldo.elegir_motor().nombre == "simulado"
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert respaldo.elegir_motor().nombre == "simulado"
    assert cliente.get("/salud").json()["modelo_activo"] == "simulado"


def test_real_sin_permiso_falla_con_503_y_sin_filtrar_valores(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    salud = cliente.get("/salud")
    assert salud.status_code == 503
    assert salud.json()["modelo_activo"] == "ninguno"
    assert "GEMINI_API_KEY" in salud.json()["motivo"]
    consulta = cliente.post("/consulta", json={"consulta": CONSULTA})
    assert consulta.status_code == 503
    assert consulta.json()["codigo"] == "modelo_no_disponible"
    assert cliente.post("/consulta", json={"consulta": ""}).status_code == 422
    monkeypatch.setenv("GEMINI_API_KEY", "valor-de-prueba")
    consulta = cliente.post("/consulta", json={"consulta": CONSULTA})
    assert consulta.status_code == 503
    assert "cliente" in consulta.json()["mensaje"]
    assert "valor-de-prueba" not in consulta.text


def test_respaldo_explicito_informa_modo_y_conserva_contrato(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    salud = cliente.get("/salud")
    assert salud.status_code == 200
    assert salud.json()["modelo_activo"] == "respaldo"
    assert "GEMINI_API_KEY" in salud.json()["motivo"]
    resultado = cliente.post("/consulta", json={"consulta": CONSULTA})
    assert resultado.status_code == 200
    assert resultado.json()["modelo_activo"] == "respaldo"
    assert resultado.json()["tarifa_desglosada"]["total_clp"] == 28000
    monkeypatch.setenv("GEMINI_API_KEY", "valor-de-prueba")
    salud = cliente.get("/salud")
    assert salud.json()["modelo_activo"] == "respaldo"
    assert "cliente" in salud.json()["motivo"]
    assert "valor-de-prueba" not in salud.text


@pytest.mark.parametrize(("variable", "valor"), [("MODELO", "reall"), ("PERMITIR_RESPALDO", "true")])
def test_configuracion_invalida_no_activa_respaldo(monkeypatch, variable, valor):
    monkeypatch.setenv(variable, valor)
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 503
    assert variable in respuesta.json()["motivo"]
