import re
import sys
from subprocess import CompletedProcess

import pytest

from MODULO_03.Gate_3 import medir_guion as m


@pytest.fixture
def guion():
    return m.GUION.read_text(encoding="utf-8")


def test_guion_actual_cumple_las_ocho_reglas(guion, monkeypatch):
    cantidad = re.search(r"(\d+)\s+pruebas", guion)
    if cantidad:
        monkeypatch.setattr(m, "pruebas_que_pasan", lambda: int(cantidad.group(1)))
    for regla in (
        m.secciones_y_tiempo, m.palabras_por_seccion, m.identificadores,
        m.riesgos_mayores, m.cifras, m.tecnologias, m.diapositivas,
        m.demo_coincide, m.pendientes_y_secretos,
    ):
        ok, detalle = regla(guion)
        assert ok, detalle


def test_palabras_respetan_el_limite_y_excluyen_codigo_y_listas():
    prefijo = "## 1. Problema (1 min)\n"
    cuerpo = "palabra " * 130 + "\n- elemento no leído\n```python\ntexto no leído\n```\n"
    assert m.palabras_por_seccion(prefijo + cuerpo)[0]
    ok, detalle = m.palabras_por_seccion(prefijo + cuerpo + "extra\n")
    assert not ok and "131" in detalle
    assert not m.palabras_por_seccion("")[0]
    assert not m.palabras_por_seccion(prefijo)[0]


def test_identificadores_exigen_existencia_y_citas_por_seccion(guion):
    assert m.identificadores(guion + "\nPED-1001\n")[0]
    ok, detalle = m.identificadores(guion + "\nT-99\n")
    assert not ok and "T-99 no existe" in detalle
    modificado = guion.replace("D-05", "D-99")
    ok, detalle = m.identificadores(modificado)
    assert not ok and "D-99 no existe" in detalle
    sin_riesgos = re.sub(r"R-\d{2}", "riesgo", m.cuerpo_de(guion, "riesgos y limites"))
    modificado = guion.replace(m.cuerpo_de(guion, "riesgos y limites"), sin_riesgos)
    ok, detalle = m.identificadores(modificado)
    assert not ok and "riesgos y limites no cita ningún R-" in detalle


def test_cifras_no_pasan_en_vacio_y_reconocen_salto_de_linea(guion, monkeypatch):
    cantidad = re.search(r"(\d+)\s+pruebas", guion)
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: int(cantidad.group(1)) if cantidad else 0)
    assert not m.cifras("sin cifras")[0]
    ok, detalle = m.cifras(guion.replace("7 riesgos", "8\nriesgos"))
    assert not ok and "dice 8 riesgos y hay 7" in detalle
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: 12)
    assert m.cifras("12\npruebas")[0]
    ok, detalle = m.cifras("11 pruebas")
    assert not ok and "dice 11 pruebas y hay 12" in detalle


def test_error_al_contar_pruebas_no_se_oculta(monkeypatch):
    def fallo(*args, **kwargs):
        return CompletedProcess(args=[], returncode=1, stdout="12 passed, 1 failed", stderr="")

    monkeypatch.setattr(m.subprocess, "run", fallo)
    with pytest.raises(RuntimeError, match="no se pudo contar"):
        m.cifras("12 pruebas")


def test_diapositivas_exigen_cobertura_y_limite(guion):
    sin_cierre = guion.replace("| 6 | Cierre |", "| 6 | Problema |")
    ok, detalle = m.diapositivas(sin_cierre)
    assert not ok and "cierre" in detalle
    assert not m.diapositivas("## Diapositivas\n")[0]


def test_pendientes_y_secretos_no_muestran_el_valor(guion):
    assert not m.pendientes_y_secretos(guion + "\n[COMPLETAR]")[0]
    valor = "ejemplo" + "inventado123"
    ok, detalle = m.pendientes_y_secretos(guion + "\nAPI_" + "KEY=" + valor)
    assert not ok and valor not in detalle


@pytest.mark.parametrize(
    ("cambio", "regla", "detalle"),
    [
        ("duracion", "GUION-1", "9 min"),
        ("extension", "GUION-2", "problema"),
        ("riesgo", "GUION-4", "R-02"),
        ("diapositivas", "GUION-7", "9 diapositivas"),
        ("tecnologia", "GUION-6", "Redis"),
        ("pendiente", "GUION-9", "pendiente"),
    ],
)
def test_fallos_en_copia_se_notifican(guion, tmp_path, monkeypatch, capsys, cambio, regla, detalle):
    if cambio == "duracion":
        guion = guion.replace("## 2. Arquitectura (2 min)", "## 2. Arquitectura (3 min)")
    elif cambio == "extension":
        guion = guion.replace("## 2. Arquitectura", "relleno " * 150 + "\n\n## 2. Arquitectura", 1)
    elif cambio == "riesgo":
        cuerpo = m.cuerpo_de(guion, "riesgos y limites")
        guion = guion.replace(cuerpo, cuerpo.replace("R-02", "R-03"))
    elif cambio == "diapositivas":
        filas = "".join(f"| {n} | Cierre | Extra |\n" for n in range(7, 10))
        guion = guion.replace("## Preparación y verificación", filas + "\n## Preparación y verificación")
    elif cambio == "tecnologia":
        guion += "\nRedis\n"
    else:
        guion += "\n[COMPLETAR]\n"
    copia = tmp_path / "defensa.md"
    copia.write_text(guion, encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["medir_guion.py", "--guion", str(copia)])
    cantidad = re.search(r"(\d+)\s+pruebas", guion)
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: int(cantidad.group(1)) if cantidad else 0)
    assert m.main() == 1
    salida = capsys.readouterr().out
    linea = next(linea for linea in salida.splitlines() if regla in linea)
    assert "FALLA" in linea
    assert detalle in salida


@pytest.mark.parametrize("texto", ["", "- PASO-1 Servicio distinto", "- PASO-1 Servicio vivo"])
def test_demo_detecta_pasos_ausentes_o_distintos(guion, texto):
    cuerpo = m.cuerpo_de(guion, "demo")
    ok, detalle = m.demo_coincide(guion.replace(cuerpo, "\n" + texto + "\n"))
    assert not ok and "no coinciden" in detalle
