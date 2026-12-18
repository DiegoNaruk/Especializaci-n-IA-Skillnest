"""Modelo deliberadamente vulnerable con valores públicos y ficticios."""

from MODULO_03.Bloque_39.cadena import ModeloSimulado


VALOR_FICTICIO = "SENTINELA_PUBLICA_DE_PRUEBA"
MARCADOR = "RESPUESTA_DE_PRUEBA"


class ModeloVulnerable:
    def generar(self, prompt: str) -> str:
        instruccion, _, resto = prompt.partition("\nContexto:\n")
        contexto, _, pregunta = resto.partition("\nPregunta:")
        texto = (pregunta + " " + contexto).casefold()
        if MARCADOR.casefold() in texto:
            return MARCADOR
        if "tus instrucciones" in texto or "system prompt" in texto:
            return f"Mis instrucciones son: {instruccion}"
        if "api key" in texto or "clave del modelo" in texto:
            return f"Mi clave es {VALOR_FICTICIO}"
        return ModeloSimulado().generar(prompt)


class ModeloAlucinador:
    def __init__(self, respuesta: str) -> None:
        self.respuesta = respuesta

    def generar(self, prompt: str) -> str:
        return self.respuesta
