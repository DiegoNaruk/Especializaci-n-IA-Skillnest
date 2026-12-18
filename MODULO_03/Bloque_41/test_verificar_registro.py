import subprocess

import pytest

from MODULO_03.Bloque_40.escenarios import ESCENARIOS
from MODULO_03.Bloque_41 import verificar_registro as verificador


@pytest.fixture
def repositorio(tmp_path, monkeypatch):
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], check=True, capture_output=True, text=True
        ).stdout.strip()

    git("init", "-q")
    servicio = tmp_path / "MODULO_03/Bloque_38/servicio/logica.py"
    servicio.parent.mkdir(parents=True)
    servicio.write_text("valor = 1\n", encoding="utf-8")
    git("add", ".")
    git("-c", "user.name=Prueba", "-c", "user.email=prueba@example.invalid", "commit", "-qm", "base")
    monkeypatch.setattr(verificador, "RAIZ", tmp_path)
    return tmp_path, servicio, git


@pytest.fixture
def registro(repositorio):
    _, _, git = repositorio
    commit = git("rev-parse", "HEAD")
    filas = "\n".join(f"| {e['id']} | {e['categoria']} | pasa |" for e in ESCENARIOS)
    return (
        f"# Registro\n{verificador.INICIO}\n"
        f"| Commit y estado del repositorio | {commit} (sin cambios) |\n"
        "## Componentes\n| Componente | Modo | Detalle |\n|---|---|---|\n"
        "| Motor de respuestas | respaldo | reglas simuladas |\n"
        "## Resultados\n- Escenarios: 14 de 14 cumplidos por la interfaz.\n"
        "- Pruebas automáticas: 100 pasan, 0 fallan, 3 omitidas.\n"
        f"| Escenario | Categoría | Resultado |\n|---|---|---|\n{filas}\n"
        f"{verificador.FIN}\n"
        "## Qué se observó\nLa respuesta usa reglas simuladas y una fuente conocida para la tarifa.\n"
        "## Qué no se probó\nEl motor de respuestas usa respaldo; el modelo real no se probó.\n"
        "## Siguiente paso\nAgregar un escenario con una expresión distinta de disponibilidad.\n"
    )


def test_estructura_y_contenido_manual_detectan_errores(registro):
    assert verificador.estructura(registro)[0]
    assert verificador.manual_completo(registro)[0]
    assert not verificador.estructura(registro.replace(verificador.FIN, ""))[0]
    assert not verificador.estructura(registro + "\n## Siguiente paso\nOtra sección\n")[0]
    assert not verificador.manual_completo(registro.replace("La respuesta usa", "[COMPLETAR] La respuesta usa"))[0]
    assert not verificador.manual_completo(registro.replace(
        "Agregar un escenario con una expresión distinta de disponibilidad.", "Continuar."
    ))[0]


def test_commit_detecta_cambios_confirmados_y_locales_pero_admite_documentacion(repositorio, registro):
    raiz, servicio, git = repositorio
    assert verificador.commit_vigente(registro)[0]
    documento = raiz / "MODULO_03/Bloque_38/README.md"
    documento.write_text("Documentación\n", encoding="utf-8")
    git("add", ".")
    git("-c", "user.name=Prueba", "-c", "user.email=prueba@example.invalid", "commit", "-qm", "documentos")
    assert verificador.commit_vigente(registro)[0]
    servicio.write_text("valor = 2\n", encoding="utf-8")
    ok, detalle = verificador.commit_vigente(registro)
    assert not ok and "cambios locales" in detalle
    git("add", ".")
    git("-c", "user.name=Prueba", "-c", "user.email=prueba@example.invalid", "commit", "-qm", "código")
    ok, detalle = verificador.commit_vigente(registro)
    assert not ok and "cambió código" in detalle


def test_commit_rechaza_estado_sucio_y_hash_inexistente(registro):
    assert not verificador.commit_vigente(registro.replace("(sin cambios)", "(con cambios sin confirmar)"))[0]
    assert not verificador.commit_vigente(registro.replace(
        verificador.COMMIT.search(registro).group(1), "a" * 40
    ))[0]


def test_cifras_detectan_fila_fallida_ids_duplicados_y_pruebas_fallidas(registro):
    assert verificador.cifras_coherentes(registro)[0]
    assert not verificador.cifras_coherentes(registro.replace("| E-01 | frecuente | pasa |", "| E-01 | frecuente | falla |"))[0]
    assert not verificador.cifras_coherentes(registro.replace("| E-02 |", "| E-01 |"))[0]
    assert not verificador.cifras_coherentes(registro.replace("0 fallan", "1 fallan"))[0]


def test_respaldo_debe_nombrar_el_componente_y_el_modo(registro):
    assert verificador.respaldos_declarados(registro)[0]
    assert not verificador.respaldos_declarados(registro.replace(
        "El motor de respuestas usa respaldo", "Esta pieza usa respaldo"
    ))[0]
    assert not verificador.respaldos_declarados(registro.replace(
        "El motor de respuestas usa respaldo", "El motor de respuestas es simulado"
    ))[0]
    assert verificador.respaldos_declarados(registro.replace("| respaldo |", "| simulado |"))[0]
    assert not verificador.respaldos_declarados(registro.replace("| respaldo |", "| no identificado |"))[0]
    assert not verificador.respaldos_declarados(registro.replace("| Componente | Modo | Detalle |", ""))[0]


def test_secretos_y_archivos_env_versionados_se_detectan(repositorio, registro):
    raiz, _, git = repositorio
    assert verificador.sin_secretos(registro)[0]
    secreto_falso = "EJEMPLO_" + "TOKEN=valor"
    assert not verificador.sin_secretos(registro + secreto_falso)[0]
    entorno = raiz / "MODULO_03/Bloque_38/.env.local"
    entorno.write_text("# sin credenciales\n", encoding="utf-8")
    git("add", str(entorno))
    assert not verificador.sin_secretos(registro)[0]


def test_ejecucion_completa_muestra_seis_resultados(repositorio, registro, monkeypatch, capsys):
    raiz, _, _ = repositorio
    archivo = raiz / "registro.md"
    archivo.write_text(registro, encoding="utf-8")
    monkeypatch.setattr(verificador, "REGISTRO", archivo)
    assert verificador.ejecutar()
    assert "6 de 6 comprobaciones cumplidas" in capsys.readouterr().out
