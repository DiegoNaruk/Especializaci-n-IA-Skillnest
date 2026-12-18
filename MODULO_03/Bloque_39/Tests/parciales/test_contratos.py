import pytest
from pydantic import BaseModel

from MODULO_03.Bloque_39 import cadena
from MODULO_03.Bloque_39.contratos import ContratoIncumplido, Fragmento, exigir


def test_fragmento_correcto_cumple_el_contrato():
    exigir(list[Fragmento], [{"fuente": "manual", "texto": "Dato"}], "recuperar")


def test_campo_renombrado_indica_faltante_y_extra_sin_valores():
    with pytest.raises(ContratoIncumplido) as error:
        exigir(
            list[Fragmento],
            [{"fuente": "manual", "contenido": "DATO_PRIVADO"}],
            "recuperar",
        )
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje
    assert "DATO_PRIVADO" not in mensaje


def test_campo_adicional_no_se_ignora():
    with pytest.raises(ContratoIncumplido, match="0.puntaje"):
        exigir(list[Fragmento], [{"fuente": "a", "texto": "b", "puntaje": 1}], "recuperar")


def test_cadena_rechaza_recuperador_con_contrato_incorrecto(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda pregunta: [{"fuente": "a", "contenido": "x"}])
    with pytest.raises(ContratoIncumplido, match="recuperar"):
        cadena.ejecutar("¿Cuál es la tarifa?")


def test_cadena_rechaza_modelo_que_devuelve_objeto(monkeypatch):
    monkeypatch.setattr(cadena.ModeloSimulado, "generar", lambda self, prompt: {"respuesta": "x"})
    with pytest.raises(ContratoIncumplido, match="generar"):
        cadena.ejecutar("¿Cuál es la tarifa?")


def test_tipo_incorrecto_no_se_convierte_silenciosamente():
    with pytest.raises(ContratoIncumplido, match="0.texto"):
        exigir(list[Fragmento], [{"fuente": "a", "texto": 123}], "recuperar")


def test_fragmento_debe_ser_diccionario():
    class FragmentoModelo(BaseModel):
        fuente: str
        texto: str

    with pytest.raises(ContratoIncumplido, match="recuperar"):
        exigir(list[Fragmento], [FragmentoModelo(fuente="a", texto="b")], "recuperar")
