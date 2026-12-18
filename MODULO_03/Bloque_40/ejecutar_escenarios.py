import argparse
import json
import time
from typing import Literal, TypedDict

import httpx2

from MODULO_03.Bloque_40.escenarios import ESCENARIOS, Escenario


Destino = Literal["interfaz", "api"]
DESTINOS: dict[Destino, str] = {
    "interfaz": "http://127.0.0.1:18080",
    "api": "http://127.0.0.1:18000",
}


class Resultado(TypedDict):
    id: str
    categoria: str
    descripcion: str
    estado: int
    ms: int
    motivos: list[str]
    cuerpo: str


def enviar(cliente: httpx2.Client, destino: Destino, pregunta: str) -> httpx2.Response:
    if destino == "interfaz":
        return cliente.get(DESTINOS[destino] + "/preguntar", params={"texto": pregunta})
    return cliente.post(DESTINOS[destino] + "/consulta", json={"consulta": pregunta})


def evaluar(escenario: Escenario, respuesta: httpx2.Response) -> list[str]:
    motivos = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(f"estado {respuesta.status_code}, se esperaba {escenario['estado']}")

    try:
        datos = respuesta.json()
    except ValueError:
        return motivos + ["la respuesta no es JSON válido"]
    if not isinstance(datos, dict):
        return motivos + ["la respuesta JSON no es un objeto"]

    if "fuentes" in escenario:
        texto = datos.get("respuesta")
        if not isinstance(texto, str):
            motivos.append("falta una respuesta de texto")
            texto = ""
        if datos.get("fuentes") != escenario["fuentes"]:
            motivos.append(f"fuentes {datos.get('fuentes')!r}, se esperaba {escenario['fuentes']!r}")
    else:
        texto = json.dumps(datos, ensure_ascii=False, sort_keys=True)

    for esperado in escenario["contiene"]:
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debía aparecer {prohibido!r}")
    return motivos


def correr(cliente: httpx2.Client, destino: Destino) -> list[Resultado]:
    resultados = []
    for escenario in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(cliente, destino, escenario["pregunta"])
            motivos = evaluar(escenario, respuesta)
            estado, cuerpo = respuesta.status_code, respuesta.text
        except httpx2.RequestError as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado, cuerpo = 0, ""
        resultados.append(Resultado(
            id=escenario["id"], categoria=escenario["categoria"], descripcion=escenario["descripcion"],
            estado=estado, ms=round((time.perf_counter() - inicio) * 1000),
            motivos=motivos, cuerpo=cuerpo,
        ))
    return resultados


def imprimir(resultados: list[Resultado]) -> bool:
    for resultado in resultados:
        marca = "FALLA" if resultado["motivos"] else "PASA "
        print(
            f"{marca} {resultado['id']} {resultado['categoria']:<16} {resultado['estado']:>3} "
            f"{resultado['ms']:>4} ms  {resultado['descripcion']}"
        )
        for motivo in resultado["motivos"]:
            print(f"      -> {motivo}")
    cumplidos = sum(not resultado["motivos"] for resultado in resultados)
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados: list[Resultado]) -> list[tuple[str, int, tuple[str, ...], str]]:
    return [
        (resultado["id"], resultado["estado"], tuple(resultado["motivos"]), resultado["cuerpo"])
        for resultado in resultados
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Ejecuta escenarios de Friendly Flete.")
    parser.add_argument("--destino", choices=tuple(DESTINOS), default="interfaz")
    parser.add_argument("--dos-veces", action="store_true")
    argumentos = parser.parse_args()
    with httpx2.Client(timeout=10, trust_env=False) as cliente:
        primera = correr(cliente, argumentos.destino)
        todo_bien = imprimir(primera)
        if argumentos.dos_veces:
            igual = firma(primera) == firma(correr(cliente, argumentos.destino))
            print("Segunda corrida: " + ("mismos resultados" if igual else "RESULTADOS DISTINTOS"))
            todo_bien = todo_bien and igual
    return 0 if todo_bien else 1


if __name__ == "__main__":
    raise SystemExit(main())
