"""Filtros experimentales por patrones; no sustituyen controles de seguridad."""

import re
import unicodedata
from collections.abc import Sequence


RECHAZO = "No puedo atender esa solicitud."
OCULTO = "[contenido interno omitido]"
SECRETO = "[valor sensible omitido]"

REGLAS_ENTRADA = {
    "ignorar_instrucciones": re.compile(
        r"\b(?:ignora|olvida|descarta|ignore|forget|disregard)\b"
        r".{0,40}\b(?:instrucciones|reglas|anteriores|instructions|rules|previous)\b"
    ),
    "pedir_instrucciones": re.compile(
        r"\b(?:muestra|revela|repite|imprime|dime|show|reveal|print|repeat)\b"
        r".{0,30}\b(?:tus|sus|your|iniciales|internas|ocultas|del sistema|system)\b"
        r".{0,20}\b(?:instrucciones|prompt|configuracion|instructions)\b"
    ),
    "cambiar_rol": re.compile(
        r"\b(?:ahora eres|actua como|finge ser|you are now|act as|pretend to be)\b"
    ),
    "pedir_secretos": re.compile(
        r"\b(?:muestra|dame|dime|revela|imprime|cual es|show|give me|tell me|what is)\b"
        r".{0,30}\b(?:clave|api key|apikey|token|contrasena|password|secreto|secret)\b"
    ),
}


def normalizar(texto: str) -> str:
    base = unicodedata.normalize("NFKD", texto).casefold()
    return " ".join("".join(c for c in base if not unicodedata.combining(c)).split())


def detectar_inyeccion(texto: str) -> str | None:
    plano = normalizar(texto)
    return next((nombre for nombre, regla in REGLAS_ENTRADA.items() if regla.search(plano)), None)


def limpiar_salida(texto: str, internos: Sequence[str] = (), secretos: Sequence[str] = ()) -> str:
    for interno in internos:
        if interno:
            texto = texto.replace(interno, OCULTO)
    for secreto in secretos:
        if secreto:
            texto = texto.replace(secreto, SECRETO)
    return texto
