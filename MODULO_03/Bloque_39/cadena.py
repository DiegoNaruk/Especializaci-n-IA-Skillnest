import unicodedata
from typing import Protocol

from MODULO_03.Bloque_39.contratos import Fragmento, exigir


class EntradaManual(Fragmento):
    palabras: tuple[str, ...]


class Modelo(Protocol):
    def generar(self, prompt: str) -> str: ...


MANUAL: list[EntradaManual] = [
    {
        "fuente": "tarifario_fletes_ligeros",
        "palabras": ("cotiza", "tarifa", "precio"),
        "texto": "La tarifa simulada entre Talagante y San Bernardo es de 28000 CLP.",
    },
    {
        "fuente": "tarifario_fletes_ligeros",
        "palabras": ("disponibilidad", "horario"),
        "texto": "La disponibilidad del servicio debe confirmarse con un operador.",
    },
]

SIN_INFORMACION = "No encuentro información en los datos simulados."


def recuperar(pregunta: str) -> list[Fragmento]:
    consulta = "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", pregunta.casefold())
        if unicodedata.category(caracter) != "Mn"
    )
    return [
        {"fuente": entrada["fuente"], "texto": entrada["texto"]}
        for entrada in MANUAL
        if any(palabra in consulta for palabra in entrada["palabras"])
    ]


def construir_prompt(pregunta: str, fragmentos: list[Fragmento]) -> str:
    contexto = "\n".join(f"- {fragmento['texto']}" for fragmento in fragmentos)
    return (
        "Responde usando solo los datos disponibles.\n"
        f"Contexto:\n{contexto}\n"
        f"Pregunta: {pregunta}"
    )


class ModeloSimulado:
    def generar(self, prompt: str) -> str:
        _, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nPregunta:")
        lineas = [linea[2:] for linea in contexto.splitlines() if linea.startswith("- ")]
        return lineas[0] if lineas else SIN_INFORMACION


def empaquetar(texto: str, fragmentos: list[Fragmento]) -> tuple[str, list[str]]:
    fuentes: list[str] = []
    for fragmento in fragmentos:
        if fragmento["fuente"] not in fuentes:
            fuentes.append(fragmento["fuente"])
    return texto, fuentes


def ejecutar(pregunta: str, modelo: Modelo | None = None) -> tuple[str, list[str]]:
    if modelo is None:
        modelo = ModeloSimulado()
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    prompt = construir_prompt(pregunta, fragmentos)
    respuesta = modelo.generar(prompt)
    exigir(str, respuesta, "generar")
    return empaquetar(respuesta, fragmentos)
