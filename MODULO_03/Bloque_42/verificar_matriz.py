"""Verifica la matriz propia, su cobertura y el registro en memoria."""

import argparse
import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from MODULO_03.Bloque_38.servicio.main import app
from MODULO_03.Bloque_42.ejecutar_matriz import DIRECTORIO, Resultado, cargar, ejecutar, huella
from MODULO_03.Bloque_42.matriz_modelo import Escenario


FICHA = DIRECTORIO.parent / "Bloque_33" / "ficha_diseno_funcional.md"
TIPOS = {"valido", "invalido", "borde"}
CODIGO = re.compile(r"\b(?:RF|RNF|CA)-\d{2}\b")


def estructura(matriz: list[Escenario]) -> tuple[bool, str]:
    problemas = []
    vistos = set()
    tipos = set()
    if len(matriz) < 4:
        problemas.append(f"hay {len(matriz)}, se piden al menos 4")
    for escenario in matriz:
        if not isinstance(escenario, dict):
            problemas.append("un escenario no es un objeto")
            continue
        identificador = escenario.get("id")
        if not isinstance(identificador, str) or not identificador.strip():
            problemas.append("un escenario no tiene identificador válido")
            continue
        if identificador in vistos:
            problemas.append(f"{identificador}: id repetido")
        vistos.add(identificador)
        tipo = escenario.get("tipo")
        if not isinstance(tipo, str) or tipo not in TIPOS:
            problemas.append(f"{identificador}: tipo inválido {tipo!r}")
        else:
            tipos.add(tipo)
        if not isinstance(escenario.get("escenario"), str) or not escenario["escenario"].strip():
            problemas.append(f"{identificador}: falta descripción")
        peticion = escenario.get("peticion")
        if (
            not isinstance(peticion, dict)
            or not isinstance(peticion.get("metodo"), str)
            or peticion["metodo"] not in {"GET", "POST"}
        ):
            problemas.append(f"{identificador}: petición inválida")
        elif not isinstance(peticion.get("ruta"), str) or not peticion["ruta"].startswith("/"):
            problemas.append(f"{identificador}: ruta inválida")
        elif "json" in peticion and not isinstance(peticion["json"], dict):
            problemas.append(f"{identificador}: cuerpo JSON inválido")
        if not isinstance(escenario.get("esperado"), dict):
            problemas.append(f"{identificador}: falta esperado")
        if not isinstance(escenario.get("cubre"), list):
            problemas.append(f"{identificador}: falta lista cubre")
    if faltan := TIPOS - tipos:
        problemas.append(f"faltan tipos {sorted(faltan)}")
    return (False, "; ".join(problemas)) if problemas else (True, f"{len(matriz)} escenarios, los tres tipos")


def esperado_verificable(matriz: list[Escenario]) -> tuple[bool, str]:
    problemas = []
    for escenario in matriz:
        esperado = escenario["esperado"]
        identificador = escenario["id"]
        estado = esperado.get("estado")
        if type(estado) is not int or not 100 <= estado <= 599:
            problemas.append(f"{identificador}: estado HTTP inválido")
        contiene = esperado.get("contiene")
        if not isinstance(contiene, list) or any(not isinstance(x, str) or not x for x in contiene):
            problemas.append(f"{identificador}: contiene debe ser una lista de textos no vacíos")
        elif not (contiene or "fuentes" in esperado or esperado.get("campos") or esperado.get("campos_requeridos")):
            problemas.append(f"{identificador}: solo comprueba el estado")
        for campo in ("fuentes", "no_contiene", "campos_requeridos"):
            if campo in esperado and (
                not isinstance(esperado[campo], list)
                or any(not isinstance(x, str) or not x for x in esperado[campo])
            ):
                problemas.append(f"{identificador}: {campo} debe ser una lista de textos no vacíos")
        if "campos" in esperado and not isinstance(esperado["campos"], dict):
            problemas.append(f"{identificador}: campos debe ser un objeto")
    return (False, "; ".join(problemas)) if problemas else (True, "estado y contenido en cada esperado")


def trazabilidad(matriz: list[Escenario], ruta: Path = FICHA) -> tuple[bool, str]:
    try:
        ficha = ruta.read_text(encoding="utf-8")
    except OSError as error:
        return False, f"no se pudo leer la ficha: {error}"
    declarados = set(re.findall(r"(?m)^\s*-\s*((?:RF|RNF|CA)-\d{2})(?::|\s*\()", ficha))
    alcance = re.search(r"(?m)^Imprescindible:\s*(.+)$", ficha)
    if not declarados or not alcance:
        return False, "faltan códigos declarados o el alcance imprescindible en la ficha"
    exigidos = set(CODIGO.findall(alcance.group(1)))
    if not exigidos or not exigidos <= declarados:
        return False, "los imprescindibles de la ficha faltan o no están declarados"
    usados: set[str] = set()
    problemas = []
    for escenario in matriz:
        cubre = escenario["cubre"]
        if not cubre:
            problemas.append(f"{escenario['id']}: no cubre nada")
        for codigo in cubre:
            if not isinstance(codigo, str) or codigo not in declarados:
                problemas.append(f"{escenario['id']}: {codigo!r} no está declarado en la ficha")
            else:
                usados.add(codigo)
    if sin := exigidos - usados:
        problemas.append(f"imprescindibles sin escenario: {sorted(sin)}")
    return (False, "; ".join(problemas)) if problemas else (True, f"{len(usados)} códigos, con los imprescindibles")


def registro_vigente(
    matriz: list[Escenario], ruta: Path, resultados: list[Resultado],
) -> tuple[bool, str]:
    try:
        texto = ruta.read_text(encoding="utf-8")
    except OSError as error:
        return False, f"no se pudo leer el registro: {error}"
    firma = re.search(r"(?m)^Huella de la matriz: ([0-9a-f]{12})$", texto)
    actual = huella(matriz)
    if not firma or firma.group(1) != actual:
        return False, f"huella del registro {firma.group(1) if firma else 'ausente'}, la matriz es {actual}"
    filas = {}
    for linea in texto.splitlines():
        if not linea.startswith("| ") or linea == "| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |":
            continue
        celdas = [celda.strip() for celda in re.split(r"(?<!\\)\|", linea)[1:-1]]
        if len(celdas) != 8 or celdas[0] in filas:
            return False, "tabla del registro inválida o con identificadores repetidos"
        filas[celdas[0]] = (celdas[6], celdas[7].replace(r"\|", "|"))
    observados = {}
    for resultado in resultados:
        estado = f"HTTP {resultado['estado']}" if resultado["estado"] else "sin respuesta, estado 0"
        marca = "FALLA" if resultado["motivos"] else "PASA"
        observados[resultado["id"]] = f"{marca} ({estado})"
    if {identificador: fila[0] for identificador, fila in filas.items()} != observados:
        return False, "el registro no coincide con los resultados actuales; vuelve a ejecutarlo con --escribir"
    for escenario, resultado in zip(matriz, resultados, strict=True):
        hallazgo = escenario.get("hallazgo")
        if (
            resultado["motivos"] and resultado["estado"] and isinstance(hallazgo, dict)
            and isinstance(hallazgo.get("clasificacion"), str) and isinstance(hallazgo.get("decision"), str)
        ):
            detalle = f"{hallazgo['clasificacion']}: {hallazgo['decision']}"
            if detalle not in filas[escenario["id"]][1]:
                return False, f"{escenario['id']}: falta el hallazgo en el registro"
    return True, f"registro de la matriz {actual}"


def clasificadas(matriz: list[Escenario], resultados: list[Resultado]) -> tuple[bool, str]:
    problemas = []
    fallas = 0
    for escenario, resultado in zip(matriz, resultados, strict=True):
        if not resultado["motivos"]:
            continue
        fallas += 1
        identificador = escenario["id"]
        hallazgo = escenario.get("hallazgo")
        if resultado["estado"] == 0:
            problemas.append(f"{identificador}: entorno sin respuesta")
        elif not isinstance(hallazgo, dict) or not hallazgo.get("clasificacion"):
            problemas.append(f"{identificador}: falla sin clasificar")
        elif hallazgo["clasificacion"] != "limitacion":
            problemas.append(f"{identificador}: {hallazgo['clasificacion']} abierta")
        elif not isinstance(hallazgo.get("decision"), str) or len(hallazgo["decision"].strip()) < 20:
            problemas.append(f"{identificador}: decisión demasiado corta")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{fallas} limitación(es) declarada(s)" if fallas else "ninguna falla"


def sin_errores_5xx(resultados: list[Resultado]) -> tuple[bool, str]:
    malos = [resultado["id"] for resultado in resultados if 500 <= resultado["estado"] <= 599]
    return (False, f"respuestas 5xx en {malos}") if malos else (True, "ningún escenario provoca un 5xx")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matriz", default="matriz_pruebas", help="Módulo que contiene MATRIZ.")
    args = parser.parse_args()
    try:
        matriz = cargar(args.matriz, validar=False)
        forma = estructura(matriz)
        esperado = esperado_verificable(matriz) if forma[0] else (False, "no evaluado: estructura inválida")
        cobertura = trazabilidad(matriz) if forma[0] else (False, "no evaluado: estructura inválida")
        if forma[0] and esperado[0]:
            with TestClient(app, raise_server_exceptions=False) as cliente:
                resultados = ejecutar(cliente, matriz)
            ruta = DIRECTORIO / "docs" / f"{args.matriz.rsplit('.', 1)[-1]}.md"
            registro = registro_vigente(matriz, ruta, resultados)
            fallas = clasificadas(matriz, resultados)
            errores = sin_errores_5xx(resultados)
        else:
            registro = fallas = errores = (False, "no evaluado: matriz inválida")
        comprobaciones = [
            ("MAT-1", "estructura", forma), ("MAT-2", "esperado claro", esperado),
            ("MAT-3", "trazabilidad", cobertura), ("MAT-4", "registro vigente", registro),
            ("MAT-5", "fallas clasificadas", fallas), ("MAT-6", "sin errores 5xx", errores),
        ]
        for codigo, nombre, (ok, detalle) in comprobaciones:
            print(f"{'PASA' if ok else 'FALLA'} {codigo} {nombre} -> {detalle}")
        cumplidas = sum(ok for _, _, (ok, _) in comprobaciones)
        print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
        return 0 if cumplidas == len(comprobaciones) else 1
    except (ImportError, AttributeError, OSError, ValueError) as error:
        print(f"No se pudo verificar la matriz: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
