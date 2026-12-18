import subprocess

import httpx2
import pytest

from MODULO_03.Bloque_41 import registrar_ejecucion as registro


def test_regenerar_conserva_todo_lo_que_rodea_la_zona_automatica():
    previo = f"Prólogo\n{registro.INICIO}\nanterior\n{registro.FIN}\nNotas manuales\n"
    assert registro.armar("nueva", previo) == (
        f"Prólogo\n{registro.INICIO}\nnueva\n{registro.FIN}\nNotas manuales\n"
    )


@pytest.mark.parametrize("previo", [
    "Notas sin marcas",
    f"{registro.FIN}\n{registro.INICIO}",
    f"{registro.INICIO}\n{registro.FIN}\n{registro.FIN}",
])
def test_rechaza_marcas_incompletas_invertidas_o_duplicadas(previo):
    with pytest.raises(ValueError):
        registro.armar("nueva", previo)


def test_secreto_no_sobrescribe_registro(tmp_path, monkeypatch):
    archivo = tmp_path / "registro.md"
    previo = f"{registro.INICIO}\nanterior\n{registro.FIN}\nNotas\n"
    archivo.write_text(previo, encoding="utf-8")
    monkeypatch.setattr(registro, "REGISTRO", archivo)
    monkeypatch.setattr(registro, "zona_automatica", lambda _: "PRUEBA_" + "TOKEN=valor")
    with pytest.raises(ValueError, match="forma de secreto"):
        registro.registrar("prueba")
    assert archivo.read_text(encoding="utf-8") == previo


def test_si_un_servicio_no_responde_no_ejecuta_los_escenarios(monkeypatch):
    monkeypatch.setattr(registro, "imagenes", lambda _: ["imágenes sanas"])
    monkeypatch.setattr(registro.verificador, "solucion_responde", lambda _: (False, "sin respuesta"))
    monkeypatch.setattr(
        registro.ee, "correr",
        lambda *_: pytest.fail("No debe ejecutar escenarios con un servicio detenido"),
    )
    with pytest.raises(RuntimeError, match="sin respuesta"):
        registro.zona_automatica("prueba")


def test_detecta_cambios_sin_confirmar_y_excluye_el_registro(monkeypatch):
    llamadas = []

    def comando(*args):
        llamadas.append(args)
        return "abc123" if args[1] == "rev-parse" else " M servicio/logica.py"

    monkeypatch.setattr(registro, "comando", comando)
    assert registro.commit_del_codigo() == "abc123 (con cambios sin confirmar)"
    assert any(arg.endswith("Bloque_41/docs/registro_ejecucion.md") for arg in llamadas[1])


def test_pytest_con_error_de_recopilacion_no_se_presenta_como_cero_fallos(monkeypatch):
    monkeypatch.setattr(
        registro.subprocess, "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args, 2, stdout="", stderr="error"),
    )
    with pytest.raises(RuntimeError, match="no completó"):
        registro.pruebas()


def test_composicion_no_sana_no_se_registra(monkeypatch):
    salida = '{"Service":"api","State":"running","Health":"healthy","ID":"123","Image":"api"}\n'
    salida += '{"Service":"interfaz","State":"exited","Health":""}'
    monkeypatch.setattr(registro, "comando", lambda *args: salida if "compose" in args else "sha256:abc")
    with pytest.raises(RuntimeError, match="interfaz no está sano"):
        registro.imagenes("prueba")


def test_modo_del_registro_proviene_de_salud_y_exige_motivo():
    def responder(request):
        return httpx2.Response(200, json={"modelo_activo": "respaldo", "motivo": "cliente no integrado"})

    with httpx2.Client(transport=httpx2.MockTransport(responder)) as cliente:
        assert registro.modelo_en_salud(cliente) == ("respaldo", "Reglas simuladas; cliente no integrado")

    def sin_motivo(request):
        return httpx2.Response(200, json={"modelo_activo": "respaldo"})

    with httpx2.Client(transport=httpx2.MockTransport(sin_motivo)) as cliente:
        with pytest.raises(ValueError, match="motivo"):
            registro.modelo_en_salud(cliente)
