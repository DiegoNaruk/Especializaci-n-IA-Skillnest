"""Comprueba la matriz frente a defectos aislados en una copia del servicio."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


RAIZ = Path(__file__).resolve().parents[4]
BLOQUE = RAIZ / "MODULO_03" / "Bloque_42"


@pytest.fixture
def copia_proyecto(tmp_path: Path) -> Path:
    destino = tmp_path / "MODULO_03"
    shutil.copytree(
        RAIZ / "MODULO_03" / "Bloque_38" / "servicio",
        destino / "Bloque_38" / "servicio",
        ignore=shutil.ignore_patterns("__pycache__", "test_*.py"),
    )
    matriz = destino / "Bloque_42"
    matriz.mkdir(parents=True)
    for nombre in ("matriz_modelo.py", "matriz_pruebas.py", "ejecutar_matriz.py"):
        shutil.copy2(BLOQUE / nombre, matriz / nombre)
    return tmp_path


def entorno_copia(raiz: Path) -> dict[str, str]:
    entorno = os.environ.copy()
    entorno.update({
        "PYTHONPATH": str(raiz), "PYTHONDONTWRITEBYTECODE": "1",
        "MODELO": "simulado", "PERMITIR_RESPALDO": "0",
    })
    return entorno


def ejecutar_copia(raiz: Path, antes: str, despues: str, solo_cuatro: bool) -> subprocess.CompletedProcess[str]:
    esquema = raiz / "MODULO_03" / "Bloque_38" / "servicio" / "esquemas.py"
    original = esquema.read_text(encoding="utf-8")
    assert original.count(antes) == 1
    esquema.write_text(original.replace(antes, despues), encoding="utf-8")
    if solo_cuatro:
        matriz = raiz / "MODULO_03" / "Bloque_42" / "matriz_pruebas.py"
        with matriz.open("a", encoding="utf-8") as archivo:
            archivo.write("\nMATRIZ = MATRIZ[:4]\n")
    return subprocess.run(
        [sys.executable, "-m", "MODULO_03.Bloque_42.ejecutar_matriz", "--matriz", "matriz_pruebas"],
        cwd=raiz, env=entorno_copia(raiz), capture_output=True, text=True, timeout=30, check=False,
    )


@pytest.mark.parametrize(
    ("antes", "despues", "resultado", "detalle"),
    [
        ("max_length=500,", "max_length=501,", 1, "FALLA MP-03"),
        ("str_strip_whitespace=True", "str_strip_whitespace=False", 0, "4 de 4 cumplidos"),
        ("consulta: str = Field(", 'consulta: str = Field(default="abc",', 1, "FALLA MP-02"),
    ],
)
def test_cuatro_escenarios_ante_defectos(copia_proyecto, antes, despues, resultado, detalle):
    ejecucion = ejecutar_copia(copia_proyecto, antes, despues, solo_cuatro=True)
    assert ejecucion.returncode == resultado, ejecucion.stdout + ejecucion.stderr
    assert detalle in ejecucion.stdout


def test_espacios_detectados_por_el_nuevo_escenario(copia_proyecto):
    ejecucion = ejecutar_copia(
        copia_proyecto, "str_strip_whitespace=True", "str_strip_whitespace=False", solo_cuatro=False,
    )
    assert ejecucion.returncode == 1, ejecucion.stdout + ejecucion.stderr
    assert "FALLA MP-05" in ejecucion.stdout


def test_diagnostico_de_espacios_en_copia_sin_recorte(copia_proyecto):
    ejecutar_copia(copia_proyecto, "str_strip_whitespace=True", "str_strip_whitespace=False", solo_cuatro=True)
    codigo = (
        "from fastapi.testclient import TestClient; "
        "from MODULO_03.Bloque_38.servicio.main import app; "
        "r = TestClient(app).post('/consulta', json={'consulta': '     '}); "
        "print(r.status_code)"
    )
    prueba = subprocess.run(
        [sys.executable, "-c", codigo], cwd=copia_proyecto, env=entorno_copia(copia_proyecto),
        capture_output=True, text=True, timeout=30, check=False,
    )
    assert prueba.returncode == 0, prueba.stderr
    assert prueba.stdout.strip() == "200"
