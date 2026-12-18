from copy import deepcopy

import httpx2

from MODULO_03.Bloque_42.ejecutar_matriz import ejecutar, escribir_registro, huella, motivos_de_falla
from MODULO_03.Bloque_42.matriz_modelo import MATRIZ, Esperado


def test_evalua_contenido_fuentes_y_campos():
    esperado: Esperado = {
        "estado": 200, "contiene": ["No encuentro"], "fuentes": [],
        "no_contiene": ["28000"], "campos": {"tarifa_desglosada": None},
    }
    respuesta = httpx2.Response(200, json={
        "respuesta": "Tarifa estimada", "fuentes": ["tarifario"],
        "tarifa_desglosada": {"total_clp": 28000},
    })
    motivos = motivos_de_falla(esperado, respuesta)
    assert len(motivos) == 4
    assert any("falta 'No encuentro'" in motivo for motivo in motivos)
    assert any("no debía aparecer '28000'" in motivo for motivo in motivos)
    assert any("fuentes" in motivo for motivo in motivos)
    assert any("tarifa_desglosada" in motivo for motivo in motivos)


def test_no_acepta_campo_ausente_como_valor_nulo():
    respuesta = httpx2.Response(200, json={"respuesta": "No encuentro", "fuentes": []})
    motivos = motivos_de_falla(
        {"estado": 200, "contiene": ["No encuentro"], "fuentes": [], "campos": {"tarifa_desglosada": None}},
        respuesta,
    )
    assert motivos == ["falta el campo 'tarifa_desglosada'"]


def test_conexion_fallida_se_clasifica_como_entorno():
    def sin_conexion(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError("sin conexión", request=request)

    with httpx2.Client(transport=httpx2.MockTransport(sin_conexion), base_url="http://test") as cliente:
        resultados = ejecutar(cliente, MATRIZ[:1])
    assert resultados[0]["estado"] == 0
    assert resultados[0]["motivos"] == ["entorno: sin respuesta (ConnectError)"]


def test_huella_cambia_con_la_matriz_y_registro_usa_resultados(tmp_path):
    copia = deepcopy(MATRIZ[:1])
    firma = huella(copia)
    assert firma == huella(deepcopy(copia))
    copia[0]["escenario"] += " modificado"
    assert firma != huella(copia)
    ruta = tmp_path / "matriz.md"
    escribir_registro(
        [{"id": copia[0]["id"], "estado": 0, "ms": 0, "motivos": ["entorno: sin respuesta"]}],
        copia, ruta, "HTTP",
    )
    registro = ruta.read_text(encoding="utf-8")
    assert huella(copia) in registro
    assert "0 de 1 cumplidos" in registro
    assert "Modo: HTTP" in registro
    assert "FALLA (sin respuesta, estado 0)" in registro
    assert "entorno: sin respuesta" in registro
