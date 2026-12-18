import pytest
from fastapi.testclient import TestClient

from MODULO_03.Bloque_38.servicio import config
from MODULO_03.Bloque_38.servicio.main import app


def test_sin_clave_el_servicio_arranca_y_el_acceso_explicito_falla(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ENTORNO", raising=False)
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    respuesta = TestClient(app).get("/salud")
    assert respuesta.json() == {
        "estado": "ok", "entorno": "desarrollo", "modelo": "sin clave",
        "modelo_activo": "simulado", "motivo": None,
    }
    assert TestClient(app).get("/docs").status_code == 200
    with pytest.raises(config.ConfiguracionIncompleta, match="GEMINI_API_KEY"):
        config.clave_modelo()


def test_salud_indica_clave_sin_revelarla_y_lee_cambios(monkeypatch):
    valor = "simulacion-local"
    monkeypatch.setenv("GEMINI_API_KEY", valor)
    monkeypatch.setenv("ENTORNO", "prueba")
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    respuesta = TestClient(app).get("/salud")
    assert respuesta.json() == {
        "estado": "ok", "entorno": "prueba", "modelo": "configurado",
        "modelo_activo": "simulado", "motivo": None,
    }
    assert valor not in respuesta.text
    assert config.clave_modelo() == valor
    monkeypatch.setenv("GEMINI_API_KEY", "")
    assert not config.modelo_configurado()
