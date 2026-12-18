import json
import re
import unicodedata
from pathlib import Path

from MODULO_03.Bloque_38.servicio.esquemas import EstadoEnvio, Respuesta, TarifaDesglosada


TARIFARIO = json.loads(
    (Path(__file__).parent / "datos" / "tarifario_fletes_ligeros.json").read_text(
        encoding="utf-8"
    )
)
PEDIDOS = {"FF-001": "pendiente"}


def _normalizar(texto: str) -> str:
    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto.casefold())
        if unicodedata.category(caracter) != "Mn"
    )


def responder(consulta: str) -> Respuesta:
    texto = _normalizar(consulta)
    if not re.search(r"\b(cotiz\w*|tarifa\w*|precio\w*)\b", texto):
        return Respuesta(
            respuesta="No encuentro esa información en los datos simulados.",
            tarifa_desglosada=None,
            condiciones=None,
            fuentes=[],
        )

    origen = re.search(r"\bdesde\s+([^,.?]+?)(?=\s+(?:a|hasta)\s+|$)", texto)
    destino = re.search(r"\b(?:a|hasta)\s+([^,.?]+)", texto)
    if not origen or not destino:
        faltante = "origen" if not origen else "destino"
        return Respuesta(
            respuesta=f"Falta indicar el {faltante} del flete.",
            tarifa_desglosada=None,
            condiciones=None,
            fuentes=[],
        )

    if (
        origen.group(1).strip() != _normalizar(TARIFARIO["origen"])
        or destino.group(1).strip() != _normalizar(TARIFARIO["destino"])
        or not re.search(r"\bcarga\s+liviana\b", texto)
    ):
        return Respuesta(
            respuesta="No hay una tarifa simulada para ese tramo o tipo de carga.",
            tarifa_desglosada=None,
            condiciones=None,
            fuentes=[],
        )

    base = TARIFARIO["tarifa_base_clp"]
    recargos = TARIFARIO["recargos_clp"]
    respuesta = f"La tarifa estimada simulada es de {base + recargos} CLP."
    if re.search(r"\b(?:disponibilidad|disponible)\b", texto):
        respuesta = f"{respuesta} {TARIFARIO['condiciones']}"
    return Respuesta(
        respuesta=respuesta,
        tarifa_desglosada=TarifaDesglosada(
            tarifa_base_clp=base, recargos_clp=recargos, total_clp=base + recargos
        ),
        condiciones=TARIFARIO["condiciones"],
        fuentes=[TARIFARIO["nombre"]],
    )


def estado_envio(pedido_id: str) -> EstadoEnvio | None:
    codigo = pedido_id.upper()
    estado = PEDIDOS.get(codigo)
    if estado is None:
        return None
    return EstadoEnvio(pedido_id=codigo, estado=estado, simulado=True)
