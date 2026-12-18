import pytest

from MODULO_03.Bloque_38.servicio import config


def test_entorno_predeterminado(monkeypatch):
    monkeypatch.delenv("ENTORNO", raising=False)
    assert config.entorno() == "desarrollo"


def test_entorno_configurado(monkeypatch):
    monkeypatch.setenv("ENTORNO", "prueba")
    assert config.entorno() == "prueba"


def test_modelo_con_clave_ficticia(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-ficticia")
    assert config.modelo_configurado() is True
    assert config.clave_modelo() == "clave-ficticia"


def test_clave_vacia_no_configura_modelo(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    assert config.modelo_configurado() is False
    with pytest.raises(config.ConfiguracionIncompleta, match="GEMINI_API_KEY"):
        config.clave_modelo()


def test_clave_ausente_falla_explicita(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert config.modelo_configurado() is False
    with pytest.raises(config.ConfiguracionIncompleta, match="GEMINI_API_KEY"):
        config.clave_modelo()


def test_contrato_configuracion_y_error_sin_filtrar_clave(monkeypatch):
    monkeypatch.setenv("ENTORNO", "prueba")
    monkeypatch.setenv("GEMINI_API_KEY", "valor-ficticio")
    assert isinstance(config.entorno(), str)
    assert isinstance(config.modelo_configurado(), bool)
    assert isinstance(config.clave_modelo(), str)
    monkeypatch.delenv("GEMINI_API_KEY")
    assert isinstance(config.modelo_configurado(), bool)
    with pytest.raises(config.ConfiguracionIncompleta) as error:
        config.clave_modelo()
    assert "valor-ficticio" not in str(error.value)
