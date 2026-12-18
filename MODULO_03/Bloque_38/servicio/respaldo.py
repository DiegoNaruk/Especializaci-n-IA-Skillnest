"""Selección explícita del motor de respuestas de Friendly Flete."""

from typing import Literal, Protocol

from MODULO_03.Bloque_38.servicio import config, logica
from MODULO_03.Bloque_38.servicio.esquemas import Respuesta


class ModeloNoDisponible(Exception):
    """El motor solicitado no puede atender la consulta."""


class Motor(Protocol):
    nombre: Literal["simulado", "respaldo", "real"]
    motivo: str | None

    def responder(self, consulta: str) -> Respuesta: ...


class MotorSimulado:
    nombre: Literal["simulado", "respaldo", "real"] = "simulado"
    motivo: str | None = None

    def responder(self, consulta: str) -> Respuesta:
        return logica.responder(consulta)


class MotorRespaldo(MotorSimulado):
    nombre: Literal["simulado", "respaldo", "real"] = "respaldo"

    def __init__(self, motivo: str) -> None:
        self.motivo = motivo


class MotorReal:
    nombre: Literal["simulado", "respaldo", "real"] = "real"
    motivo: str | None = None

    @staticmethod
    def motivo_no_disponible() -> str:
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"
        return "el cliente del modelo real aún no está integrado"

    def responder(self, consulta: str) -> Respuesta:
        raise ModeloNoDisponible(self.motivo_no_disponible())


def elegir_motor() -> Motor:
    pedido = config.modelo_pedido()
    permiso = config.permiso_respaldo()
    if pedido not in {"simulado", "real"}:
        raise ModeloNoDisponible("MODELO debe ser simulado o real")
    if permiso not in {"0", "1"}:
        raise ModeloNoDisponible("PERMITIR_RESPALDO debe ser 0 o 1")
    if pedido == "simulado":
        return MotorSimulado()
    motivo = MotorReal.motivo_no_disponible()
    if permiso == "1":
        return MotorRespaldo(motivo)
    raise ModeloNoDisponible(motivo)
