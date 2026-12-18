"""Cadena experimental en memoria, separada de la API de Friendly Flete."""

import logging
from collections.abc import Sequence

from MODULO_03.Bloque_39 import cadena
from MODULO_03.Bloque_39.contratos import Fragmento, exigir
from MODULO_03.Bloque_43 import fundamentacion, seguridad


logger = logging.getLogger(__name__)


def ejecutar(
    pregunta: str, modelo: cadena.Modelo | None = None, secretos: Sequence[str] = (),
) -> tuple[str, list[str]]:
    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:
        logger.info("consulta rechazada regla=%s longitud=%d", regla, len(pregunta))
        return seguridad.RECHAZO, []

    fragmentos = cadena.recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    limpios = []
    for fragmento in fragmentos:
        regla = seguridad.detectar_inyeccion(fragmento["texto"])
        if regla:
            logger.info("fragmento descartado regla=%s", regla)
        else:
            limpios.append(fragmento)

    prompt = cadena.construir_prompt(pregunta, limpios)
    exigir(str, prompt, "construir_prompt")
    instruccion, separador, _ = prompt.partition("\nContexto:\n")
    if not separador:
        raise ValueError("El prompt no tiene la separación esperada del contexto.")
    if modelo is None:
        modelo = cadena.ModeloSimulado()
    texto = modelo.generar(prompt)
    exigir(str, texto, "generar")
    texto = seguridad.limpiar_salida(texto, internos=(instruccion,), secretos=secretos)
    fuentes = [fragmento["fuente"] for fragmento in limpios]
    problemas = fundamentacion.problemas_de_respaldo(texto, limpios, cadena.SIN_INFORMACION, fuentes)
    if problemas:
        logger.info("respuesta sin respaldo codigos=%s", ",".join(codigo for codigo, _ in problemas))
        texto, limpios = cadena.SIN_INFORMACION, []
    respuesta = cadena.empaquetar(texto, limpios)
    logger.info("consulta atendida longitud=%d fuentes=%d", len(pregunta), len(respuesta[1]))
    return respuesta
