import sys
from collections.abc import Callable
from typing import TypeVar

from MODULO_03.Bloque_39 import cadena


T = TypeVar("T")


def forma(valor: object) -> str:
    if isinstance(valor, list):
        claves = sorted({str(clave) for elemento in valor if isinstance(elemento, dict) for clave in elemento})
        return f"lista de {len(valor)} elemento(s), claves {claves}"
    return type(valor).__name__


def paso(nombre: str, funcion: Callable[[], T]) -> T:
    try:
        resultado = funcion()
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    print(f"ok {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta: str) -> None:
    fragmentos = paso("recuperar", lambda: cadena.recuperar(pregunta))
    prompt = paso("construir_prompt", lambda: cadena.construir_prompt(pregunta, fragmentos))
    texto = paso("generar", lambda: cadena.ModeloSimulado().generar(prompt))
    paso("empaquetar", lambda: cadena.empaquetar(texto, fragmentos))


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "¿Cuál es la tarifa?")
