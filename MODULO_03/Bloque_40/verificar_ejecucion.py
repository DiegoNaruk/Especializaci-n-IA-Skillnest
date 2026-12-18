import re
import sys
from pathlib import Path

import httpx2

from MODULO_03.Bloque_40 import ejecutar_escenarios as ee
from MODULO_03.Bloque_40.escenarios import ESCENARIOS


BITACORA = Path(__file__).resolve().parent / "docs/bitacora_ajustes.md"
COLUMNAS = ("Iteración", "Qué falló", "Palanca", "Cambio", "Antes", "Después", "Decisión")
CIFRA = re.compile(r"(\d+) de (\d+)")


def escenarios_completos() -> tuple[bool, str]:
    ids = [escenario["id"] for escenario in ESCENARIOS]
    categorias = {escenario["categoria"] for escenario in ESCENARIOS}
    problemas = []
    if len(ESCENARIOS) < 10:
        problemas.append("se requieren al menos 10 escenarios")
    if len(ids) != len(set(ids)) or not all(ids):
        problemas.append("identificadores vacíos o repetidos")
    if len(categorias) < 4:
        problemas.append("se requieren al menos 4 categorías")
    faltantes = {"fuera de alcance", "error esperado", "control"} - categorias
    if faltantes:
        problemas.append(f"faltan categorías {sorted(faltantes)}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(ids)} escenarios en {len(categorias)} categorías"


def leer_bitacora() -> list[dict[str, str]]:
    filas = []
    encabezado = False
    for linea in BITACORA.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        if not encabezado:
            if tuple(celdas) != COLUMNAS:
                raise ValueError("el encabezado debe tener las siete columnas requeridas")
            encabezado = True
        elif all(celda and set(celda) <= set("-: ") for celda in celdas):
            continue
        elif len(celdas) != len(COLUMNAS):
            raise ValueError("una fila no tiene siete columnas")
        else:
            filas.append(dict(zip(COLUMNAS, celdas)))
    if not encabezado:
        raise ValueError("falta la tabla de iteraciones")
    return filas


def bitacora_completa(filas: list[dict[str, str]]) -> tuple[bool, str]:
    problemas = []
    mejoras = 0
    if len(filas) < 2:
        problemas.append("se requieren al menos dos iteraciones")
    for fila in filas:
        if any(not fila[columna] for columna in COLUMNAS):
            problemas.append(f"iteración {fila['Iteración']}: hay campos vacíos")
            continue
        antes = CIFRA.fullmatch(fila["Antes"])
        despues = CIFRA.fullmatch(fila["Después"])
        if not antes or not despues:
            problemas.append(f"iteración {fila['Iteración']}: cifras inválidas")
            continue
        a, total_a = map(int, antes.groups())
        d, total_d = map(int, despues.groups())
        if total_a == 0 or total_a != total_d or a > total_a or d > total_d:
            problemas.append(f"iteración {fila['Iteración']}: totales inconsistentes")
        elif fila["Decisión"].lower() not in ("conservar", "descartar"):
            problemas.append(f"iteración {fila['Iteración']}: decisión inválida")
        elif fila["Decisión"].lower() == "conservar" and d > a:
            mejoras += 1
    if not mejoras:
        problemas.append("ninguna iteración conservada mejoró el resultado")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(filas)} iteraciones, {mejoras} mejoras conservadas"


def solucion_responde(cliente: httpx2.Client) -> tuple[bool, str]:
    problemas = []
    for nombre, base in ee.DESTINOS.items():
        try:
            respuesta = cliente.get(base + "/salud")
            datos = respuesta.json()
            if respuesta.status_code != 200 or not isinstance(datos, dict) or datos.get("estado") != "ok":
                problemas.append(f"{nombre}: salud inválida (HTTP {respuesta.status_code})")
        except httpx2.RequestError:
            problemas.append(f"{nombre}: no responde")
        except ValueError:
            problemas.append(f"{nombre}: salud no es JSON válido")
    return (False, "; ".join(problemas)) if problemas else (True, "interfaz y API responden en /salud")


def escenarios_cumplen(resultados: list[ee.Resultado]) -> tuple[bool, str]:
    fallidos = [resultado["id"] for resultado in resultados if resultado["motivos"]]
    total = len(resultados)
    if total != len(ESCENARIOS):
        return False, f"se ejecutaron {total} de {len(ESCENARIOS)} escenarios"
    if fallidos:
        return False, f"{total - len(fallidos)} de {total}; fallan {fallidos}"
    return True, f"{total} de {total} escenarios cumplidos"


def repetible_y_coherente(
    primera: list[ee.Resultado], segunda: list[ee.Resultado], filas: list[dict[str, str]]
) -> tuple[bool, str]:
    if ee.firma(primera) != ee.firma(segunda):
        return False, "dos corridas dieron resultados distintos"
    if len(primera) != len(ESCENARIOS):
        return False, "la corrida no incluye todos los escenarios"
    conservadas = [fila for fila in filas if fila["Decisión"].lower() == "conservar"]
    cifra = CIFRA.fullmatch(conservadas[-1]["Después"]) if conservadas else None
    if cifra is None:
        return False, "la bitácora no tiene una cifra conservada válida"
    anotado = tuple(map(int, cifra.groups()))
    real = (sum(not resultado["motivos"] for resultado in primera), len(primera))
    if anotado != real:
        return False, f"la bitácora dice {anotado[0]} de {anotado[1]}; la corrida da {real[0]} de {real[1]}"
    return True, f"dos corridas iguales; {real[0]} de {real[1]} como en la bitácora"


def ejecutar(cliente: httpx2.Client) -> bool:
    cumplidas = 0

    def mostrar(identificador: str, descripcion: str, resultado: tuple[bool, str]) -> bool:
        nonlocal cumplidas
        ok, evidencia = resultado
        print(f"{'PASA' if ok else 'FALLA'} {identificador} {descripcion} -> {evidencia}")
        cumplidas += int(ok)
        return ok

    mostrar("EJE-1", "escenarios completos", escenarios_completos())
    try:
        filas = leer_bitacora()
        estado_bitacora = bitacora_completa(filas)
    except (OSError, ValueError) as error:
        filas = []
        estado_bitacora = (False, str(error))
    mostrar("EJE-2", "bitácora de ajustes", estado_bitacora)
    if mostrar("EJE-3", "la solución responde", solucion_responde(cliente)):
        primera = ee.correr(cliente, "interfaz")
        mostrar("EJE-4", "los escenarios se cumplen", escenarios_cumplen(primera))
        segunda = ee.correr(cliente, "interfaz")
        mostrar("EJE-5", "repetible y coherente con la bitácora", repetible_y_coherente(primera, segunda, filas))
    print(f"\n{cumplidas} de 5 comprobaciones cumplidas")
    return cumplidas == 5


if __name__ == "__main__":
    with httpx2.Client(timeout=5, trust_env=False) as cliente:
        sys.exit(0 if ejecutar(cliente) else 1)
