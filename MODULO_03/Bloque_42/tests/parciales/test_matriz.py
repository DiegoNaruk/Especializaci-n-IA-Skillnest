from copy import deepcopy
import socket

import httpx2
from fastapi.testclient import TestClient

from MODULO_03.Bloque_38.servicio.main import app
from MODULO_03.Bloque_42.ejecutar_matriz import ejecutar, huella, motivos_de_falla
from MODULO_03.Bloque_42.matriz_pruebas import MATRIZ


def test_acepta_estado_contenido_y_fuentes_correctos():
    respuesta = httpx2.Response(200, json={"respuesta": "Tarifa 28000", "fuentes": ["tarifario"]})
    esperado = {"estado": 200, "contiene": ["28000"], "fuentes": ["tarifario"]}
    assert motivos_de_falla(esperado, respuesta) == []


def test_detecta_estado_distinto():
    respuesta = httpx2.Response(200, json={"mensaje": "consulta"})
    assert motivos_de_falla({"estado": 422, "contiene": ["consulta"]}, respuesta) == [
        "estado 200, se esperaba 422",
    ]


def test_detecta_contenido_ausente_y_prohibido():
    respuesta = httpx2.Response(200, json={"mensaje": "incorrecto"})
    motivos = motivos_de_falla(
        {"estado": 200, "contiene": ["correcto esperado"], "no_contiene": ["incorrecto"]}, respuesta,
    )
    assert motivos == ["falta 'correcto esperado'", "no debía aparecer 'incorrecto'"]


def test_detecta_fuentes_incorrectas():
    respuesta = httpx2.Response(200, json={"respuesta": "Sin datos", "fuentes": ["tarifario"]})
    motivos = motivos_de_falla({"estado": 200, "contiene": ["Sin datos"], "fuentes": []}, respuesta)
    assert motivos == ["fuentes ['tarifario'], se esperaba []"]


def test_rechaza_respuesta_sin_json_valido():
    respuesta = httpx2.Response(500, text="error")
    motivos = motivos_de_falla({"estado": 200, "contiene": ["respuesta"]}, respuesta)
    assert motivos == ["estado 500, se esperaba 200", "la respuesta no es JSON válido"]
    assert all(isinstance(motivo, str) for motivo in motivos)


def test_huella_cambia_al_modificar_una_expectativa():
    copia = deepcopy(MATRIZ)
    assert huella(copia) == huella(MATRIZ)
    copia[0]["esperado"]["contiene"].append("otra respuesta")
    assert huella(copia) != huella(MATRIZ)


def test_matriz_en_memoria_no_necesita_conexion(monkeypatch):
    def sin_red(*_args, **_kwargs):
        raise AssertionError("La matriz no debe abrir conexiones de red")

    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    monkeypatch.setattr(socket.socket, "connect", sin_red)
    with TestClient(app, raise_server_exceptions=False) as cliente:
        resultados = ejecutar(cliente, MATRIZ)
    assert all(not resultado["motivos"] for resultado in resultados)
