from pathlib import Path

import pytest

from contar_friccion import faltan_secciones, leer_diario, main


def test_diario_agrupa_secciones_y_admite_tuberia_escapada(tmp_path: Path):
    ruta = tmp_path / "diario.md"
    ruta.write_text(
        "| 1 | Salida a \\| b | Falta una guía | instalacion |\n"
        "| 2 | Otro caso | Falta otra guía | Instalación |\n",
        encoding="utf-8",
    )
    assert leer_diario(ruta) == ["Instalación", "Instalación"]


@pytest.mark.parametrize(
    "contenido",
    [
        "| 1 | texto | falta | Instalación | columna extra |\n",
        "| 1 | texto | falta | Instalación |\n| 1 | otro | falta | Requisitos |\n",
        "| 1 | texto | falta | sección inventada |\n",
        "| 1 | texto | falta | Instalación\n",
        "| 1 | texto | falta | Instalación |\n2 | otro | falta | Requisitos |\n",
    ],
)
def test_diario_invalido_no_se_cuenta_en_silencio(tmp_path: Path, contenido: str):
    ruta = tmp_path / "diario.md"
    ruta.write_text(contenido, encoding="utf-8")
    assert main(["--diario", str(ruta)]) == 2


def test_readme_minimo_y_encabezados_dentro_de_codigo():
    texto = "# Ejemplo\nUna línea.\n\n## Uso\n```\n## Instalación\n```\n"
    assert faltan_secciones(texto, ["Descripción", "Instalación"]) == ["Descripción", "Instalación"]


def test_readme_con_secciones_requeridas(tmp_path: Path):
    diario = tmp_path / "diario.md"
    diario.write_text("| 1 | texto | falta | Instalación |\n", encoding="utf-8")
    readme = tmp_path / "README.md"
    readme.write_text("# Proyecto\n\n## Instalacion\nInstrucciones.\n", encoding="utf-8")
    assert main(["--diario", str(diario), "--readme", str(readme)]) == 0
