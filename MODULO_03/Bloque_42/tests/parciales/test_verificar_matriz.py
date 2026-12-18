from copy import deepcopy

from MODULO_03.Bloque_42.ejecutar_matriz import Resultado, escribir_registro
from MODULO_03.Bloque_42.matriz_pruebas import MATRIZ
from MODULO_03.Bloque_42.verificar_matriz import (
    clasificadas,
    estructura,
    esperado_verificable,
    registro_vigente,
    sin_errores_5xx,
    trazabilidad,
)


def resultados_correctos() -> list[Resultado]:
    return [{"id": e["id"], "estado": 200, "ms": 0, "motivos": []} for e in MATRIZ]


def test_estructura_detecta_identificador_repetido_y_tipo_ausente():
    matriz = deepcopy(MATRIZ)
    matriz[1]["id"] = matriz[0]["id"]
    for escenario in matriz:
        if escenario["tipo"] == "borde":
            escenario["tipo"] = "valido"
    ok, detalle = estructura(matriz)
    assert not ok
    assert "id repetido" in detalle
    assert "faltan tipos ['borde']" in detalle


def test_esperado_no_puede_comprobar_solo_estado():
    matriz = deepcopy(MATRIZ)
    matriz[0]["esperado"] = {"estado": 200, "contiene": []}
    ok, detalle = esperado_verificable(matriz)
    assert not ok
    assert "MP-01: solo comprueba el estado" in detalle


def test_trazabilidad_detecta_codigo_inexistente_y_requisito_sin_cubrir():
    matriz = deepcopy(MATRIZ)
    for escenario in matriz:
        escenario["cubre"] = [c for c in escenario["cubre"] if c != "RF-03"]
    matriz[3]["cubre"] = ["RF-99"]
    ok, detalle = trazabilidad(matriz)
    assert not ok
    assert "RF-99" in detalle
    assert "RF-03" in detalle


def test_registro_detecta_huella_y_resultado_desactualizados(tmp_path):
    matriz = deepcopy(MATRIZ)
    resultados = resultados_correctos()
    ruta = tmp_path / "matriz.md"
    escribir_registro(resultados, matriz, ruta, "en memoria")
    assert registro_vigente(matriz, ruta, resultados)[0]
    modificada = deepcopy(matriz)
    modificada[0]["esperado"]["contiene"].append("otro")
    assert not registro_vigente(modificada, ruta, resultados)[0]
    resultados[0]["estado"] = 500
    resultados[0]["motivos"] = ["error"]
    assert not registro_vigente(matriz, ruta, resultados)[0]


def test_solo_acepta_limitacion_con_decision_y_rechaza_entorno():
    escenario = deepcopy(MATRIZ[:1])
    resultados: list[Resultado] = [{"id": "MP-01", "estado": 200, "ms": 0, "motivos": ["error"]}]
    assert not clasificadas(escenario, resultados)[0]
    escenario[0]["hallazgo"] = {"clasificacion": "expectativa", "decision": "Se debe corregir la expectativa errónea"}
    assert not clasificadas(escenario, resultados)[0]
    escenario[0]["hallazgo"] = {"clasificacion": "limitacion", "decision": "pendiente"}
    assert not clasificadas(escenario, resultados)[0]
    escenario[0]["hallazgo"] = {"clasificacion": "limitacion", "decision": "Se documenta esta limitación pendiente"}
    assert clasificadas(escenario, resultados)[0]
    resultados[0]["estado"] = 0
    assert not clasificadas(escenario, resultados)[0]


def test_detecta_respuesta_5xx():
    resultados = resultados_correctos()
    resultados[1]["estado"] = 503
    ok, detalle = sin_errores_5xx(resultados)
    assert not ok
    assert "MP-02" in detalle
