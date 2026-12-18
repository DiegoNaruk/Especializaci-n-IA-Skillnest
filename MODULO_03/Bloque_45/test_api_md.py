from copy import deepcopy
import json
import os
import shlex
import socket

import pytest
import httpx2

import generar_api_md as generador
from ejemplos_api import EJEMPLOS
from MODULO_03.Bloque_38.servicio import logica


def test_ejemplos_cubren_cada_operacion_del_contrato():
    assert generador.sin_ejemplos(generador.app.openapi()) == []
    texto = generador.documento()
    assert "## POST /consulta" in texto
    assert "HTTP **404**" in texto and "HTTP **422**" in texto and "HTTP **503**" in texto


def test_curl_preserva_el_json_y_la_cabecera():
    ejemplo = deepcopy(EJEMPLOS[2])
    ejemplo["json"] = {"consulta": "¿Cuánto cuesta? O'Brien"}
    orden = shlex.split(generador.curl(ejemplo))
    assert "--include" in orden
    assert "Content-Type: application/json" in orden
    assert json.loads(orden[orden.index("--data") + 1]) == ejemplo["json"]


def test_reglas_incluyen_longitud_formato_y_opcion_enumerada():
    assert "mínimo 3" in generador.regla({"minLength": 3, "maxLength": 500})
    assert "FF-" in generador.regla({"pattern": "^FF-\\d{3}$"})
    assert "simulado" in generador.regla({"anyOf": [{"enum": ["simulado", "real"]}, {"type": "null"}]})


def test_documento_editado_y_cambio_en_respuesta_se_detectan(tmp_path, monkeypatch):
    ruta = tmp_path / "api.md"
    monkeypatch.setattr(generador, "SALIDA", ruta)
    assert generador.main([]) == 0
    assert generador.main(["--comprobar"]) == 0
    ruta.write_text(ruta.read_text(encoding="utf-8") + "Cambio manual\n", encoding="utf-8")
    assert generador.main(["--comprobar"]) == 1
    assert generador.main([]) == 0
    monkeypatch.setitem(logica.TARIFARIO, "tarifa_base_clp", logica.TARIFARIO["tarifa_base_clp"] + 1)
    assert generador.main(["--comprobar"]) == 1


def test_operacion_nueva_sin_ejemplo_impide_generar():
    spec = deepcopy(generador.app.openapi())
    spec["paths"]["/version"] = {"get": {"summary": "Versión", "responses": {"200": {"description": "OK"}}}}
    assert "GET /version" in generador.sin_ejemplos(spec)
    with pytest.raises(ValueError, match="sin ejemplos: GET /version"):
        generador.documento(spec)


def test_un_estado_inesperado_no_se_publica_como_ejemplo():
    ejemplos = deepcopy(EJEMPLOS)
    ejemplos[0]["estado_esperado"] = 500
    with pytest.raises(ValueError, match="E-01: HTTP 200"):
        generador.documento(ejemplos=ejemplos)


def test_ambiente_aislado_y_sin_conexiones_de_red(monkeypatch):
    def sin_red(*_args, **_kwargs):
        raise AssertionError("El generador no debe usar la red")

    monkeypatch.setattr(socket.socket, "connect", sin_red)
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "VALOR_FICTICIO_DE_PRUEBA")
    texto = generador.documento()
    assert "VALOR_FICTICIO_DE_PRUEBA" not in texto
    assert '"modelo_activo": "simulado"' in texto
    assert os.environ["MODELO"] == "real"
    assert os.environ["GEMINI_API_KEY"] == "VALOR_FICTICIO_DE_PRUEBA"


def test_ejemplo_con_ruta_inexistente_no_se_ignora():
    ejemplos = deepcopy(EJEMPLOS)
    ejemplos[0]["ruta"] = "/no-existe"
    with pytest.raises(ValueError, match="E-01"):
        generador.documento(ejemplos=ejemplos)


@pytest.mark.parametrize("indice", [0, 2, 4, 7])
def test_ejemplo_python_envia_la_misma_peticion(indice, monkeypatch, capsys):
    ejemplo = EJEMPLOS[indice]
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    with generador.TestClient(generador.app, raise_server_exceptions=False) as cliente:
        def solicitud(metodo, url, **opciones):
            return cliente.request(metodo, url, **opciones)

        monkeypatch.setattr(httpx2, "request", solicitud)
        comando = generador.powershell(ejemplo)
        exec(comando.split('"', 1)[1][:-1], {})
    assert capsys.readouterr().out.startswith(str(ejemplo["estado_esperado"]))


def test_tabla_de_pedidos_refleja_datos_del_servicio(monkeypatch):
    monkeypatch.setitem(logica.PEDIDOS, "FF-777", "en prueba")
    texto = generador.documento()
    assert "| `FF-777` | en prueba |" in texto
    assert "**Campos de la respuesta**" in texto
