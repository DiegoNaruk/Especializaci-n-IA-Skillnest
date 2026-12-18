"""Ejecuta una matriz en memoria o por HTTP y puede guardar su registro."""

import argparse
import hashlib
import importlib
import json
import re
import sys
import time
from datetime import date
from pathlib import Path
from typing import TypedDict

import httpx2
from fastapi.testclient import TestClient

from MODULO_03.Bloque_42.matriz_modelo import Escenario, Esperado


DIRECTORIO = Path(__file__).resolve().parent


class Resultado(TypedDict):
    id: str
    estado: int
    ms: int
    motivos: list[str]


def cargar(nombre: str, validar: bool = True) -> list[Escenario]:
    if not re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", nombre):
        raise ValueError("El nombre de la matriz debe ser un módulo Python.")
    modulo = nombre if "." in nombre else f"MODULO_03.Bloque_42.{nombre}"
    matriz = importlib.import_module(modulo).MATRIZ
    if not isinstance(matriz, list) or (validar and not matriz):
        raise ValueError("MATRIZ debe ser una lista no vacía.")
    if validar:
        ids = [escenario["id"] for escenario in matriz]
        if len(set(ids)) != len(ids):
            raise ValueError("La matriz tiene identificadores repetidos.")
    return matriz


def motivos_de_falla(esperado: Esperado, respuesta: httpx2.Response) -> list[str]:
    motivos = []
    if respuesta.status_code != esperado["estado"]:
        motivos.append(f"estado {respuesta.status_code}, se esperaba {esperado['estado']}")
    try:
        cuerpo = respuesta.json()
    except ValueError:
        return motivos + ["la respuesta no es JSON válido"]
    if not isinstance(cuerpo, dict):
        return motivos + ["la respuesta JSON no es un objeto"]
    texto_cuerpo = json.dumps(cuerpo, ensure_ascii=False, sort_keys=True)
    if "fuentes" in esperado:
        texto = cuerpo.get("respuesta")
        if not isinstance(texto, str):
            return motivos + ["falta una respuesta de texto"]
    else:
        texto = texto_cuerpo
    for frase in esperado["contiene"]:
        if frase not in texto:
            motivos.append(f"falta {frase!r}")
    for frase in esperado.get("no_contiene", []):
        if frase in texto_cuerpo:
            motivos.append(f"no debía aparecer {frase!r}")
    if "fuentes" in esperado and cuerpo.get("fuentes") != esperado["fuentes"]:
        motivos.append(f"fuentes {cuerpo.get('fuentes')!r}, se esperaba {esperado['fuentes']!r}")
    for campo in esperado.get("campos_requeridos", []):
        if campo not in cuerpo:
            motivos.append(f"falta el campo {campo!r}")
    for campo, valor in esperado.get("campos", {}).items():
        if campo not in cuerpo:
            motivos.append(f"falta el campo {campo!r}")
        elif cuerpo[campo] != valor:
            motivos.append(f"{campo} {cuerpo[campo]!r}, se esperaba {valor!r}")
    return motivos


def ejecutar(cliente: httpx2.Client, matriz: list[Escenario]) -> list[Resultado]:
    resultados = []
    for escenario in matriz:
        peticion = escenario["peticion"]
        inicio = time.perf_counter()
        try:
            respuesta = cliente.request(peticion["metodo"], peticion["ruta"], json=peticion.get("json"))
            estado = respuesta.status_code
            motivos = motivos_de_falla(escenario["esperado"], respuesta)
        except httpx2.RequestError as error:
            estado = 0
            motivos = [f"entorno: sin respuesta ({type(error).__name__})"]
        resultados.append(Resultado(
            id=escenario["id"], estado=estado,
            ms=round((time.perf_counter() - inicio) * 1000), motivos=motivos,
        ))
    return resultados


def huella(matriz: list[Escenario]) -> str:
    texto = json.dumps(matriz, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def imprimir(resultados: list[Resultado], matriz: list[Escenario]) -> bool:
    for resultado, escenario in zip(resultados, matriz, strict=True):
        marca = "FALLA" if resultado["motivos"] else "PASA"
        print(f"{marca:5} {resultado['id']} {escenario['tipo']:8} {resultado['estado']:3} {resultado['ms']:4} ms")
        for motivo in resultado["motivos"]:
            print(f"      -> {motivo}")
    pasan = sum(not resultado["motivos"] for resultado in resultados)
    print(f"\nEscenarios: {pasan} de {len(resultados)} cumplidos")
    return pasan == len(resultados)


def escribir_registro(resultados: list[Resultado], matriz: list[Escenario], ruta: Path, modo: str) -> None:
    pasan = sum(not resultado["motivos"] for resultado in resultados)
    lineas = [
        "# Matriz de Pruebas", "", f"Fecha: {date.today().isoformat()}",
        f"Modo: {modo}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {pasan} de {len(resultados)} cumplidos", "",
        "| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for resultado, escenario in zip(resultados, matriz, strict=True):
        peticion = escenario["peticion"]
        cuerpo = f" {json.dumps(peticion['json'], ensure_ascii=False)}" if "json" in peticion else ""
        solicitud = f"{peticion['metodo']} {peticion['ruta']}{cuerpo}"
        if len(solicitud) > 100:
            solicitud = solicitud[:97] + "..."
        esperado = json.dumps(escenario["esperado"], ensure_ascii=False)
        hallazgo = escenario.get("hallazgo")
        detalle = (
            f"{hallazgo['clasificacion']}: {hallazgo['decision']}"
            if hallazgo and resultado["estado"] != 0 else ""
        )
        if resultado["motivos"]:
            detalle += ("; " if detalle else "") + "; ".join(resultado["motivos"])
        estado = f"HTTP {resultado['estado']}" if resultado["estado"] else "sin respuesta, estado 0"
        campos = [
            resultado["id"], escenario["tipo"], escenario["escenario"], solicitud,
            esperado, ", ".join(escenario["cubre"]),
            f"{'FALLA' if resultado['motivos'] else 'PASA'} ({estado})", detalle,
        ]
        lineas.append("| " + " | ".join(campo.replace("|", r"\|").replace("\n", " ") for campo in campos) + " |")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matriz", default="matriz_modelo", help="Módulo que contiene MATRIZ.")
    parser.add_argument("--url", help="URL de la API; si se omite, usa la aplicación en memoria.")
    parser.add_argument("--escribir", action="store_true", help="Guarda el registro de la ejecución.")
    args = parser.parse_args()
    try:
        matriz = cargar(args.matriz)
        if args.url:
            cliente = httpx2.Client(base_url=args.url, timeout=10, trust_env=False)
        else:
            from MODULO_03.Bloque_38.servicio.main import app

            cliente = TestClient(app, raise_server_exceptions=False)
        with cliente:
            resultados = ejecutar(cliente, matriz)
        ok = imprimir(resultados, matriz)
        if args.escribir:
            ruta = DIRECTORIO / "docs" / f"{args.matriz.rsplit('.', 1)[-1]}.md"
            escribir_registro(resultados, matriz, ruta, "HTTP" if args.url else "en memoria")
            print(f"Registro escrito en {ruta}")
        return 0 if ok else 1
    except (ImportError, AttributeError, OSError, ValueError) as error:
        print(f"No se pudo ejecutar la matriz: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
