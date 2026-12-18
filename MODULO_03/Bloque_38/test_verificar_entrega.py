from MODULO_03.Bloque_37 import verificar_dockerfile
from MODULO_03.Bloque_38.verificar_entrega import validar_revision


def revision_ejemplo():
    encabezado = (
        "Revisor: Persona de prueba\n"
        "Repositorio revisado: ejemplo\n"
        "Fecha: 2026-01-01\n"
        "Se siguió únicamente: README.md\n"
    )
    criterios = "".join(f"- VC-{numero} (criterio): PASA - evidencia\n" for numero in range(1, 7))
    return encabezado + criterios + "Sin hallazgos\n"


def test_revision_pendiente_no_se_considera_completa():
    assert not validar_revision("Revisor: PENDIENTE\n")[0]
    assert not validar_revision("Estado: PENDIENTE\n" + revision_ejemplo())[0]
    assert validar_revision(revision_ejemplo())[0]


def test_revision_con_falla_necesita_hallazgo_y_decision():
    revision = revision_ejemplo().replace("VC-2 (criterio): PASA", "VC-2 (criterio): FALLA")
    assert not validar_revision(revision)[0]
    revision += "- Hallazgo 1 (VC-2): falta una variable\n  Decisión: aceptado - se documentó\n"
    assert validar_revision(revision)[0]


def test_verificador_usa_dockerignore_del_contexto(tmp_path, capsys):
    archivo = tmp_path / "Dockerfile"
    archivo.write_text(
        "FROM python:3.14-slim\nCOPY requirements.txt .\nRUN pip install -r requirements.txt\n"
        "COPY app.py .\nUSER app\nHEALTHCHECK CMD true\n"
        'CMD ["uvicorn", "app:app", "--host", "0.0.0.0"]\n',
        encoding="utf-8",
    )
    assert not verificar_dockerfile.ejecutar(archivo)
    assert "FALLA DF-6" in capsys.readouterr().out
    (tmp_path / ".dockerignore").write_text(".env\n.git\n.venv\n", encoding="utf-8")
    assert verificar_dockerfile.ejecutar(archivo)
