from MODULO_03.Bloque_39.cadena import recuperar


def test_cotizacion_recupera_tarifa():
    assert [f["texto"] for f in recuperar("¿Cuál es la tarifa?")] == [
        "La tarifa simulada entre Talagante y San Bernardo es de 28000 CLP."
    ]


def test_disponibilidad_recupera_condicion():
    assert [f["texto"] for f in recuperar("¿Hay disponibilidad?")] == [
        "La disponibilidad del servicio debe confirmarse con un operador."
    ]


def test_consulta_desconocida_no_recupera_fragmentos():
    assert recuperar("¿Venden cajas de cartón?") == []


def test_normaliza_mayusculas_y_acentos():
    assert recuperar("¿CUÁL ES LA TARIFA?") == recuperar("¿cuál es la tarifa?")


def test_contrato_de_los_fragmentos():
    for pregunta in ("¿Cuál es el precio y la disponibilidad?", "Consulta desconocida"):
        fragmentos = recuperar(pregunta)
        assert isinstance(fragmentos, list)
        for fragmento in fragmentos:
            assert set(fragmento) == {"fuente", "texto"}
            assert all(isinstance(valor, str) for valor in fragmento.values())
