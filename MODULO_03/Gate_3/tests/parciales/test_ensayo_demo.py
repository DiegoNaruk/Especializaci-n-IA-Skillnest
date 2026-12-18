import sys

import pytest

from MODULO_03.Gate_3 import ensayo_demo as demo


def test_evalua_estado_contenido_y_tiempo():
    paso = demo.PASOS[0]
    texto = '{"estado":"ok","modelo_activo":"simulado"}'
    assert demo.evaluar(paso, 200, texto, 0.1)[0]
    assert "estado" in demo.evaluar(paso, 503, texto, 0.1)[1]
    assert "falta" in demo.evaluar(paso, 200, "{}", 0.1)[1]
    assert "tardó" in demo.evaluar(paso, 200, texto, 2.1)[1]


def test_tiempo_incluye_las_manos():
    assert demo.tiempo(40, 0)[0]
    assert not demo.tiempo(70, 0)[0]


def test_sin_servidores_los_pasos_http_no_pasan_en_vacio(monkeypatch):
    class Resultado:
        returncode = 1
        stdout = ""
        stderr = "no disponible"

    monkeypatch.setattr(demo.subprocess, "run", lambda *a, **k: Resultado())
    resultados = demo.ensayar({})
    assert len(resultados) == 7
    assert not any(resultado.ok for resultado in resultados)


def test_respaldo_exige_todos_los_pasos_exitosos():
    with pytest.raises(ValueError, match="incompletos"):
        demo.documento([])
    resultados = [
        demo.Resultado(p, p.estado, "respuesta", 0.1, True, "ok") for p in demo.PASOS
    ]
    texto = demo.documento(resultados)
    assert "PASO-7" in texto
    assert "ni demuestra una presentación en vivo" in texto
    with pytest.raises(ValueError, match="incompletos"):
        demo.documento(list(reversed(resultados)))
    resultados[0] = resultados[0]._replace(ok=False)
    with pytest.raises(ValueError, match="fallidos"):
        demo.documento(resultados)


def test_comprobacion_detecta_respaldo_alterado(tmp_path, monkeypatch, capsys):
    respaldo = tmp_path / "demo_respaldo.md"
    respaldo.write_text("respuesta anterior", encoding="utf-8")
    resultados = [demo.Resultado(p, p.estado, "respuesta", 0.1, True, "ok") for p in demo.PASOS]
    monkeypatch.setattr(demo, "RESPALDO", respaldo)
    monkeypatch.setattr(demo, "arrancar", lambda modo: (object(), 1234))
    monkeypatch.setattr(demo, "detener", lambda proceso: None)
    monkeypatch.setattr(demo, "ensayar", lambda puertos: resultados)
    monkeypatch.setattr(sys, "argv", ["ensayo_demo.py", "--comprobar"])
    assert demo.main() == 1
    assert "no coincide" in capsys.readouterr().out
