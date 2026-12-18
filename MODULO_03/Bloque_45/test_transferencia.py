from copy import deepcopy

import pytest

import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as verificador


@pytest.fixture
def sesion_simulada(monkeypatch, tmp_path):
    archivo = tmp_path / "documento.md"
    archivo.write_text("Corrección comprobable", encoding="utf-8")
    pasadas = [
        {"numero": 1, "fecha": "2026-01-01", "revision": "revision-1", "minutos": 34,
         "preguntas_al_autor": 1, "llego_a_respuesta": True},
        {"numero": 2, "fecha": "2026-01-02", "revision": "revision-2", "minutos": 30,
         "preguntas_al_autor": 0, "llego_a_respuesta": True},
    ]
    observaciones = [
        {"id": "T-01", "pasada": 1, "momento": "consulta", "que_paso": "No encontró el ejemplo",
         "pregunto": True, "causa": "documentacion", "arreglo": "Añadir el ejemplo",
         "estado": "resuelta", "verificacion": (str(archivo), "Corrección comprobable")},
        {"id": "T-02", "pasada": 1, "momento": "consulta", "que_paso": "No reconoció una negación",
         "pregunto": False, "causa": "producto", "arreglo": "Declarar la limitación",
         "estado": "declarada", "ref": "LIM-02"},
    ]
    monkeypatch.setattr(t, "LECTOR", "Lector de prueba")
    monkeypatch.setattr(t, "PASADAS", pasadas)
    monkeypatch.setattr(t, "OBSERVACIONES", observaciones)
    monkeypatch.setattr(reg, "REGISTRO", tmp_path / "registro.md")
    reg.REGISTRO.write_text(reg.documento(), encoding="utf-8")
    return pasadas, observaciones


def test_sin_sesion_no_se_da_la_meta_por_cumplida(monkeypatch):
    monkeypatch.setattr(t, "LECTOR", "")
    monkeypatch.setattr(t, "PASADAS", [])
    monkeypatch.setattr(t, "OBSERVACIONES", [])
    assert not verificador.estructura()[0]
    assert not verificador.meta_cumplida()[0]


def test_meta_exige_dos_pasadas_y_respeta_limites(sesion_simulada, monkeypatch):
    pasadas, _ = sesion_simulada
    assert verificador.meta_cumplida()[0]
    for cambio in ({"minutos": 30.1}, {"preguntas_al_autor": 1}, {"llego_a_respuesta": False}):
        monkeypatch.setattr(t, "PASADAS", [pasadas[0], {**pasadas[1], **cambio}])
        assert not verificador.meta_cumplida()[0]
    monkeypatch.setattr(t, "PASADAS", [pasadas[1]])
    assert not verificador.meta_cumplida()[0]


def test_preguntas_incoherentes_se_detectan(sesion_simulada):
    pasadas, _ = sesion_simulada
    pasadas[0]["preguntas_al_autor"] = 2
    ok, detalle = verificador.preguntas_coherentes()
    assert not ok and "pasada 1" in detalle


def test_arreglo_no_presente_se_detecta(sesion_simulada):
    _, observaciones = sesion_simulada
    observaciones[0]["verificacion"] = (observaciones[0]["verificacion"][0], "frase ausente")
    ok, detalle = verificador.arreglos_aplicados()
    assert not ok and "T-01" in detalle


def test_producto_sin_referencia_se_detecta(sesion_simulada):
    _, observaciones = sesion_simulada
    observaciones[1]["ref"] = "pendiente"
    ok, detalle = verificador.productos_declarados()
    assert not ok and "T-02" in detalle


def test_cambio_de_datos_o_edicion_invalida_el_registro(sesion_simulada, monkeypatch):
    assert verificador.registro_vigente()[0]
    anterior = reg.huella()
    monkeypatch.setattr(t, "META", {"minutos": 29, "preguntas": 0})
    assert reg.huella() != anterior
    assert not verificador.registro_vigente()[0]
    reg.REGISTRO.write_text(reg.documento() + "edición\n", encoding="utf-8")
    assert not verificador.registro_vigente()[0]


def test_estructura_rechaza_ids_repetidos_y_pasadas_inexistentes(sesion_simulada):
    _, observaciones = sesion_simulada
    duplicada = deepcopy(observaciones[0])
    duplicada["pasada"] = 99
    observaciones.append(duplicada)
    ok, detalle = verificador.estructura()
    assert not ok and "repetido" in detalle and "pasada inexistente" in detalle


def test_verificador_acepta_evidencia_consistente(sesion_simulada):
    assert verificador.main() == 0
