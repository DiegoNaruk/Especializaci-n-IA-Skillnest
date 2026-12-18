import shutil
import subprocess
from pathlib import Path

import pytest

import verificar_readme as verificador


def texto_readme() -> str:
    return verificador.README.read_text(encoding="utf-8")


def test_secciones_y_descripcion_obligatorias():
    texto = texto_readme()
    assert verificador.secciones_presentes(texto)[0]
    ok, detalle = verificador.secciones_presentes(texto.replace("## Decisiones técnicas", "## Otros"))
    assert not ok and "Decisiones" in detalle


def test_rutas_vacias_o_inexistentes_no_pasan():
    assert not verificador.rutas_validas("Sin rutas.")[0]
    ok, detalle = verificador.rutas_validas("[documento](docs/no_existe.md)")
    assert not ok and "docs/no_existe.md" in detalle


def test_comando_inexistente_y_operador_de_shell_se_rechazan():
    texto = texto_readme()
    roto = texto.replace("MODULO_03/Bloque_38/requirements-dev.txt\n", "MODULO_03/no_existe.txt\n", 1)
    assert not verificador.comandos_validos(roto)[0]
    inseguro = texto.replace("python3.14 -m venv .venv", "python3.14 -m venv .venv && echo no")
    assert not verificador.comandos_validos(inseguro)[0]


@pytest.mark.parametrize("expresion", ['os.environ.get("REGION_PRUEBA")', 'os.getenv("REGION_PRUEBA")', 'os.environ["REGION_PRUEBA"]'])
def test_una_variable_leida_pero_no_declarada_se_detecta(tmp_path: Path, expresion: str):
    origen = verificador.RAIZ / verificador.API
    destino = tmp_path / verificador.API
    shutil.copytree(origen / "servicio", destino / "servicio", ignore=shutil.ignore_patterns("__pycache__"))
    (destino / "interfaz").mkdir()
    shutil.copyfile(origen / "interfaz/app.py", destino / "interfaz/app.py")
    shutil.copyfile(origen / "compose.yaml", destino / "compose.yaml")
    shutil.copyfile(origen / ".env.example", destino / ".env.example")
    with (destino / "servicio/config.py").open("a", encoding="utf-8") as archivo:
        archivo.write(f"\n{expresion}\n")
    ok, detalle = verificador.variables(texto_readme(), tmp_path)
    assert not ok and "REGION_PRUEBA" in detalle


def test_puerto_desactualizado_y_secreto_ficticio_se_detectan():
    texto = texto_readme().replace("127.0.0.1:18080", "127.0.0.1:19090")
    assert not verificador.puertos(texto)[0]
    assert not verificador.sin_secretos("GEMINI_API_KEY=valor_ficticio")[0]


def test_pruebas_con_codigo_de_error_no_pasan(monkeypatch):
    def falla(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 1, stdout="una prueba falló", stderr="")

    monkeypatch.setattr(verificador.subprocess, "run", falla)
    ok, detalle = verificador.pruebas_ejecutan(texto_readme())
    assert not ok and "código 1" in detalle
