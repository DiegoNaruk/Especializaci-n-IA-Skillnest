import socket
import subprocess
from pathlib import Path

import pytest

from probar_en_frio import consulta_documentada, puerto_disponible, recorrido
from verificar_readme import README


def test_consulta_documentada_y_url_no_permitida():
    texto = README.read_text(encoding="utf-8")
    assert consulta_documentada(texto, 18000)[-1].endswith("/consulta")
    with pytest.raises(ValueError):
        consulta_documentada(texto.replace("http://127.0.0.1:18000/consulta", "http://example.invalid/consulta"), 18000)


def test_puerto_ocupado_se_detecta():
    with socket.socket() as conexion:
        conexion.bind(("127.0.0.1", 0))
        assert not puerto_disponible(conexion.getsockname()[1])


def test_clon_no_recibe_readme_sin_commit(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
    (repo / "archivo.txt").write_text("contenido\n", encoding="utf-8")
    subprocess.run(["git", "add", "archivo.txt"], cwd=repo, check=True)
    subprocess.run(
        [
            "git", "-c", "user.name=Prueba", "-c", "user.email=prueba@example.invalid",
            "-c", "core.hooksPath=/dev/null", "commit", "--quiet", "-m", "Archivo inicial",
            "-m", "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>",
        ],
        cwd=repo, check=True,
    )
    (repo / "README.md").write_text(README.read_text(encoding="utf-8"), encoding="utf-8")
    resultados = recorrido(repo)
    assert resultados[0][1]
    assert resultados[1][0] == "FRIO-2 instalación" and not resultados[1][1]
    assert "README.md" in resultados[1][2]
