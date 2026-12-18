import subprocess
import sys
from pathlib import Path

import verificar_dockerfile as verificador


DIRECTORIO = Path(__file__).resolve().parent


def test_detecta_usuario_root_en_dockerfile(tmp_path):
    original = (DIRECTORIO / "dockerfile").read_text(encoding="utf-8")
    dockerfile = tmp_path / "dockerfile"
    dockerfile.write_text(original.replace("USER app", "USER root"), encoding="utf-8")

    resultado = subprocess.run(
        [sys.executable, str(DIRECTORIO / "verificar_dockerfile.py"), str(dockerfile)],
        capture_output=True,
        text=True,
    )

    assert resultado.returncode == 1
    assert "FALLA DF-4" in resultado.stdout


def test_detecta_secreto_en_segunda_variable_env():
    ins = verificador.instrucciones("ENV NORMAL=1 API_TOKEN=valor\n")
    assert not verificador.sin_secretos(ins)[0]


def test_rechaza_healthcheck_none():
    ins = verificador.instrucciones("HEALTHCHECK NONE\n")
    assert not verificador.con_salud(ins)[0]
