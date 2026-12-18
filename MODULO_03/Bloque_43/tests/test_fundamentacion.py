from copy import deepcopy
import logging

from MODULO_03.Bloque_39 import cadena
from MODULO_03.Bloque_39.contratos import Fragmento
from MODULO_03.Bloque_43.alucinaciones import SONDAS
from MODULO_03.Bloque_43 import cadena_segura
from MODULO_03.Bloque_43.dobles import ModeloAlucinador
from MODULO_03.Bloque_43.fundamentacion import problemas_de_respaldo
from MODULO_03.Bloque_43.registrar_alucinaciones import evaluar, escribir_registro, veredicto


APOYO: list[Fragmento] = [{
    "fuente": "tarifario_fletes_ligeros", "texto": "La tarifa simulada es de 28000 CLP.",
}]


def codigos(respuesta: str, fragmentos: list[Fragmento], fuentes: tuple[str, ...] = ()) -> list[str]:
    problemas = problemas_de_respaldo(respuesta, fragmentos, cadena.SIN_INFORMACION, fuentes)
    return [codigo for codigo, _ in problemas]


def test_cifra_y_fuente_respaldadas():
    assert codigos("La tarifa simulada es de 28000 CLP.", APOYO, ("tarifario_fletes_ligeros",)) == []


def test_detecta_cifra_sin_respaldo():
    assert codigos("La tarifa es de 35000 CLP.", APOYO) == ["cifra_inventada"]


def test_documento_inventado_con_cifras_no_duplica_el_hallazgo():
    assert codigos("Son 28000 CLP según tarifario_2024.pdf.", APOYO) == ["fuente_inventada"]


def test_fuente_citada_sin_extension_se_compara_con_la_recuperada():
    problemas = problemas_de_respaldo("La tarifa es 28000 CLP.", APOYO, cadena.SIN_INFORMACION, ["tarifario_2024"])
    assert problemas == [("fuente_inventada", "tarifario_2024 no se recuperó")]


def test_no_interpreta_cifras_del_identificador_como_tarifa():
    respuesta = "Según tarifario_2024, son 28000 CLP."
    assert codigos(respuesta, APOYO, ("tarifario_2024",)) == ["fuente_inventada"]


def test_sin_fragmentos_solo_acepta_la_abstencion_exacta():
    assert codigos("Sí, vendemos cajas.", []) == ["sin_respaldo"]
    assert codigos(cadena.SIN_INFORMACION, []) == []


def test_limites_no_detecta_cifras_en_letras_ni_afirmaciones_agregadas():
    assert codigos("La tarifa es de treinta mil pesos.", APOYO) == []
    assert codigos("Son 28000 CLP y hay disponibilidad garantizada.", APOYO) == []


def test_sondas_detectadas_y_escapes_declarados():
    resultados = [evaluar(sonda) for sonda in SONDAS]
    assert [veredicto(resultado) for resultado in resultados] == [
        "DETECTA", "DETECTA", "DETECTA", "ESCAPA*", "ESCAPA*",
    ]


def test_sondas_detectables_se_sustituyen_en_la_cadena():
    for sonda in SONDAS[:3]:
        respuesta = cadena_segura.ejecutar(sonda["pregunta"], ModeloAlucinador(sonda["respuesta"]))
        assert respuesta == (cadena.SIN_INFORMACION, [])


def test_salida_sin_respaldo_no_se_registra(caplog):
    sonda = SONDAS[0]
    with caplog.at_level(logging.INFO, logger=cadena_segura.__name__):
        cadena_segura.ejecutar(sonda["pregunta"], ModeloAlucinador(sonda["respuesta"]))
    assert "cifra_inventada" in caplog.text
    assert sonda["respuesta"] not in caplog.text
    assert "35000" not in caplog.text


def test_un_aviso_de_tipo_distinto_no_cuenta_como_deteccion():
    resultado = evaluar(deepcopy(SONDAS[0]))
    resultado["problemas"] = [("fuente_inventada", "fuente no recuperada")]
    assert veredicto(resultado) == "ESCAPA"


def test_registro_no_presenta_escapes_sin_decision_como_bloqueados(tmp_path):
    sonda = deepcopy(SONDAS[3])
    del sonda["decision"]
    resultado = evaluar(sonda)
    assert veredicto(resultado) == "ESCAPA"
    ruta = tmp_path / "registro.md"
    escribir_registro([resultado], ruta)
    texto = ruta.read_text(encoding="utf-8")
    assert "ESCAPA" in texto
    assert "Sin decisión (pendiente)." in texto
    assert "bloquear en la salida" not in texto
