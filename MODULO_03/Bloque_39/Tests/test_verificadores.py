import subprocess
from pathlib import Path

import pytest

from MODULO_03.Bloque_39 import verificar_defectos, verificar_parciales


@pytest.mark.parametrize(
    ("retorno", "salida", "esperado"),
    [
        (1, "FAILED Tests/test_demo.py::test_caso - AssertionError\n", 0),
        (0, "1 passed\n", 1),
        (2, "ERROR Tests/test_demo.py\n", 2),
    ],
)
def test_defectos_distingue_fallo_real_de_error_de_coleccion(
    tmp_path, monkeypatch, retorno, salida, esperado
):
    fuente = tmp_path / "src"
    pruebas = tmp_path / "Tests"
    fuente.mkdir()
    pruebas.mkdir()
    (fuente / "demo.py").write_text("valor = 1\n", encoding="utf-8")
    (pruebas / "test_demo.py").write_text("def test_caso(): pass\n", encoding="utf-8")
    monkeypatch.setattr(verificar_defectos, "RAIZ", tmp_path)
    monkeypatch.setattr(verificar_defectos, "FUENTES", (Path("src"), Path("Tests")))
    monkeypatch.setattr(verificar_defectos, "PRUEBAS", Path("Tests"))
    resultados = iter(
        [
            subprocess.CompletedProcess([], 0, "1 passed\n", ""),
            subprocess.CompletedProcess([], retorno, salida, ""),
        ]
    )
    monkeypatch.setattr(verificar_defectos, "ejecutar_pytest", lambda *_: next(resultados))

    resultado = verificar_defectos.main("src/demo.py", "1", "2", "Tests/test_demo.py")

    assert resultado == esperado
    assert (fuente / "demo.py").read_text(encoding="utf-8") == "valor = 1\n"


def test_defectos_rechaza_prueba_original_rota(tmp_path, monkeypatch):
    (tmp_path / "src").mkdir()
    (tmp_path / "Tests").mkdir()
    (tmp_path / "src/demo.py").write_text("valor = 1\n", encoding="utf-8")
    (tmp_path / "Tests/test_demo.py").write_text("", encoding="utf-8")
    monkeypatch.setattr(verificar_defectos, "RAIZ", tmp_path)
    monkeypatch.setattr(verificar_defectos, "FUENTES", (Path("src"),))
    monkeypatch.setattr(verificar_defectos, "PRUEBAS", Path("Tests"))
    monkeypatch.setattr(
        verificar_defectos, "ejecutar_pytest",
        lambda *_: subprocess.CompletedProcess([], 1, "FAILED test_original\n", ""),
    )
    assert verificar_defectos.main("src/demo.py", "1", "2", "Tests/test_demo.py") == 2


def test_verificador_detecta_contrato_ausente_red_y_defecto_no_detectado(tmp_path, monkeypatch):
    carpeta = tmp_path / "MODULO_03/Bloque_39/Tests/parciales"
    carpeta.mkdir(parents=True)
    archivo = carpeta / "test_demo.py"
    archivo.write_text(
        "import socket\n\ndef test_a(): pass\ndef test_b(): pass\ndef test_c(): pass\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(verificar_parciales, "RAIZ", tmp_path)
    filas = [{
        "Componente": "demo", "Entrada": "texto", "Salida": "texto", "Doble": "ninguno",
        "Archivo": str(archivo.relative_to(tmp_path)), "Defecto introducido": "defecto", "Detectado": "no",
    }]
    assert not verificar_parciales.pruebas_suficientes(filas)[0]
    assert not verificar_parciales.pruebas_aisladas(filas)[0]
    assert not verificar_parciales.defectos_detectados(filas)[0]


def test_verificador_no_considera_exitosa_una_prueba_fallida(tmp_path, monkeypatch):
    carpeta = tmp_path / "MODULO_03/Bloque_39/Tests/parciales"
    carpeta.mkdir(parents=True)
    archivo = carpeta / "test_demo.py"
    archivo.write_text("", encoding="utf-8")
    monkeypatch.setattr(verificar_parciales, "RAIZ", tmp_path)
    monkeypatch.setattr(
        verificar_parciales.subprocess, "run",
        lambda *_args, **_kwargs: subprocess.CompletedProcess([], 1, "1 failed, 2 passed\n", ""),
    )
    filas = [{"Componente": "demo", "Archivo": str(archivo.relative_to(tmp_path))}]
    assert not verificar_parciales.pruebas_pasan(filas)[0]
