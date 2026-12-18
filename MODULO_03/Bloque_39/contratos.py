from typing import TypeVar, TypedDict

from pydantic import ConfigDict, TypeAdapter, ValidationError


class ContratoIncumplido(Exception):
    """Un componente entregó un valor distinto del contrato."""


class Fragmento(TypedDict):
    __pydantic_config__ = ConfigDict(extra="forbid")

    fuente: str
    texto: str


T = TypeVar("T")


def exigir(tipo: type[T], valor: object, componente: str) -> None:
    try:
        TypeAdapter(tipo).validate_python(valor, strict=True)
    except ValidationError as error:
        problemas = "; ".join(
            f"{'.'.join(str(parte) for parte in detalle['loc']) or 'valor'}: {detalle['msg']}"
            for detalle in error.errors(include_input=False, include_url=False)
        )
        raise ContratoIncumplido(f"{componente} no cumple su contrato: {problemas}") from None
