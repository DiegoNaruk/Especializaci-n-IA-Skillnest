from MODULO_03.Bloque_39.cadena import empaquetar


def test_empaquetar_retorna_respuesta_y_fuentes():
    assert empaquetar("Respuesta", [{"fuente": "a", "texto": "Dato"}]) == ("Respuesta", ["a"])


def test_no_repite_fuentes_y_preserva_el_orden():
    fragmentos = [
        {"fuente": "a", "texto": "Primero"},
        {"fuente": "b", "texto": "Segundo"},
        {"fuente": "a", "texto": "Tercero"},
    ]
    assert empaquetar("Respuesta", fragmentos)[1] == ["a", "b"]


def test_sin_fragmentos_no_hay_fuentes():
    assert empaquetar("Sin información", []) == ("Sin información", [])


def test_contrato_respuesta_y_fuentes_con_y_sin_fragmentos():
    for fragmentos in ([], [{"fuente": "a", "texto": "Dato"}]):
        resultado = empaquetar("Respuesta", fragmentos)
        assert isinstance(resultado, tuple) and len(resultado) == 2
        texto, fuentes = resultado
        assert isinstance(texto, str)
        assert isinstance(fuentes, list)
        assert all(isinstance(fuente, str) for fuente in fuentes)
