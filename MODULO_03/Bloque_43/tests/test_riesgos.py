from copy import deepcopy
import socket

import pytest

from MODULO_03.Bloque_43 import fundamentacion
from MODULO_03.Bloque_43.riesgos import RIESGOS, generar_matriz
from MODULO_03.Bloque_43.verificar_riesgos import ejecutar_evidencias, verificar


@pytest.fixture(scope="module")
def resultados():
    return ejecutar_evidencias()


@pytest.fixture
def registro(tmp_path):
    ruta = tmp_path / "matriz.md"
    ruta.write_text(generar_matriz(RIESGOS), encoding="utf-8")
    return ruta


def errores_por_regla(riesgos, registro, resultados):
    return {c.regla: c.errores for c in verificar(riesgos, registro, resultados)}


def test_verificacion_real_sin_red(monkeypatch, registro):
    def sin_red(*_args, **_kwargs):
        raise AssertionError("La verificación no debe abrir conexiones de red")

    monkeypatch.setattr(socket.socket, "connect", sin_red)
    assert all(not c.errores for c in verificar(RIESGOS, registro))


def test_estructura_y_residual_incoherentes(registro, resultados):
    riesgos = deepcopy(RIESGOS)
    riesgos[1]["id"] = riesgos[0]["id"]
    assert errores_por_regla(riesgos, registro, resultados)["RIE1"]
    riesgos = deepcopy(RIESGOS)
    riesgos[3]["probabilidad_residual"] = 1
    assert errores_por_regla(riesgos, registro, resultados)["RIE2"]
    riesgos[3]["estado"] = "parcial"
    assert errores_por_regla(riesgos, registro, resultados)["RIE2"]


def test_evidencia_desconocida_y_control_roto(monkeypatch, registro, resultados):
    riesgos = deepcopy(RIESGOS)
    riesgos[0]["evidencias"].append("ataque:DESCONOCIDO")
    assert errores_por_regla(riesgos, registro, resultados)["RIE3"]

    monkeypatch.setattr(fundamentacion, "problemas_de_respaldo", lambda *_args, **_kwargs: [])
    sin_defensa = ejecutar_evidencias()
    errores = errores_por_regla(RIESGOS, registro, sin_defensa)["RIE3"]
    assert any("sonda:H-01" in error for error in errores)


def test_limite_sin_riesgo_y_supervision_incompleta(registro, resultados):
    riesgos = deepcopy(RIESGOS)
    riesgos[2]["limites"].remove("H-04")
    riesgos[0]["supervision"]["rol"] = ""
    errores = errores_por_regla(riesgos, registro, resultados)
    assert any("H-04" in error for error in errores["RIE4"])
    assert any("R-01" in error for error in errores["RIE5"])


def test_no_basta_vincular_un_limite_sin_explicarlo(registro, resultados):
    riesgos = deepcopy(RIESGOS)
    riesgos[2]["nota"] = "Se revisará este riesgo."
    assert any("H-04" in error for error in errores_por_regla(riesgos, registro, resultados)["RIE4"])


def test_registro_desactualizado_o_alterado(registro, resultados):
    riesgos = deepcopy(RIESGOS)
    riesgos[0]["nota"] += " Cambio."
    assert errores_por_regla(riesgos, registro, resultados)["RIE6"]
    registro.write_text(registro.read_text(encoding="utf-8") + "Alteración\n", encoding="utf-8")
    assert errores_por_regla(RIESGOS, registro, resultados)["RIE6"]
