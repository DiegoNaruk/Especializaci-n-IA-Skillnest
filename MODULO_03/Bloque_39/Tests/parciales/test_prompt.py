from MODULO_03.Bloque_39.cadena import construir_prompt


def test_prompt_incluye_pregunta_y_contexto():
    prompt = construir_prompt("¿Cuánto cuesta?", [{"fuente": "a", "texto": "Tarifa de ejemplo"}])
    assert "¿Cuánto cuesta?" in prompt
    assert "Tarifa de ejemplo" in prompt


def test_varios_fragmentos_ocupan_lineas_separadas():
    fragmentos = [{"fuente": "a", "texto": "Primero"}, {"fuente": "b", "texto": "Segundo"}]
    assert "- Primero\n- Segundo" in construir_prompt("Consulta", fragmentos)


def test_contexto_vacio_no_inventa_fragmentos():
    prompt = construir_prompt("Consulta", [])
    assert "Contexto:\n\nPregunta: Consulta" in prompt


def test_contrato_prompt_es_un_texto_con_y_sin_fragmentos():
    for fragmentos in ([], [{"fuente": "a", "texto": "Dato"}]):
        assert isinstance(construir_prompt("Consulta", fragmentos), str)
