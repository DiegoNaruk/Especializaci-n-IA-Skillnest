from MODULO_03.Bloque_39.cadena import construir_prompt, ejecutar, recuperar


class ModeloEspia:
    def __init__(self):
        self.prompts = []

    def generar(self, prompt):
        self.prompts.append(prompt)
        return "Respuesta de prueba"


def test_recuperador_y_constructor_se_entienden():
    pregunta = "¿Cuál es la tarifa?"
    prompt = construir_prompt(pregunta, recuperar(pregunta))
    assert "28000 CLP" in prompt


def test_modelo_recibe_el_contexto_recuperado():
    modelo = ModeloEspia()
    texto, fuentes = ejecutar("¿Hay disponibilidad?", modelo=modelo)
    assert "debe confirmarse con un operador" in modelo.prompts[0]
    assert texto == "Respuesta de prueba"
    assert fuentes == ["tarifario_fletes_ligeros"]


def test_cadena_completa_con_modelo_simulado():
    texto, fuentes = ejecutar("¿Cuál es la tarifa?")
    assert texto == "La tarifa simulada entre Talagante y San Bernardo es de 28000 CLP."
    assert fuentes == ["tarifario_fletes_ligeros"]
