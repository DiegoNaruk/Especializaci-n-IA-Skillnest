import logging

from fastapi.testclient import TestClient

from MODULO_03.Bloque_39 import cadena
from MODULO_03.Bloque_39.demostracion import app


cliente = TestClient(app)


def test_consulta_usa_la_cadena_simulada():
    resultado = cliente.post("/consulta", json={"consulta": "¿Cuál es la tarifa?"})
    assert resultado.status_code == 200
    assert resultado.json() == {
        "respuesta": "La tarifa simulada entre Talagante y San Bernardo es de 28000 CLP.",
        "fuentes": ["tarifario_fletes_ligeros"],
    }


def test_incumplimiento_se_registra_sin_exponer_valores(monkeypatch, caplog):
    monkeypatch.setattr(
        cadena, "recuperar", lambda pregunta: [{"fuente": "a", "contenido": "DATO_PRIVADO"}]
    )
    with caplog.at_level(logging.ERROR, logger="uvicorn.error"):
        resultado = cliente.post("/consulta", json={"consulta": "¿Cuál es la tarifa?"})
    assert resultado.status_code == 500
    assert resultado.json()["codigo"] == "error_interno"
    assert "recuperar no cumple su contrato" in caplog.text
    assert "0.texto" in caplog.text and "0.contenido" in caplog.text
    assert "DATO_PRIVADO" not in caplog.text
    assert "DATO_PRIVADO" not in resultado.text
