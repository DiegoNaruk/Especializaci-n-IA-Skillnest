from MODULO_03.Bloque_39.cadena import ModeloSimulado, SIN_INFORMACION


def test_modelo_usa_primera_linea_del_contexto():
    prompt = "Contexto:\n- Primera\n- Segunda\nPregunta: Consulta"
    assert ModeloSimulado().generar(prompt) == "Primera"


def test_modelo_sin_contexto_indica_que_no_hay_informacion():
    assert ModeloSimulado().generar("Contexto:\n\nPregunta: Consulta") == SIN_INFORMACION


def test_modelo_devuelve_texto_con_contexto():
    assert isinstance(ModeloSimulado().generar("Contexto:\n- Dato\nPregunta: Consulta"), str)
