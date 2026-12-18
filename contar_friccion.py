"""Cuenta las fricciones del diario y compara sus secciones con un README."""

import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path


DIARIO = Path(__file__).resolve().parent / "docs" / "diario_de_friccion.md"
SECCIONES = (
    "Descripción", "Requisitos", "Instalación", "Configuración", "Cómo arrancar",
    "Cómo comprobar", "Pruebas", "Decisiones", "Limitaciones", "Estructura",
    "Problemas frecuentes", "Cómo detener",
)


def normal(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto).casefold()
    return " ".join("".join(c for c in texto if not unicodedata.combining(c)).split())


def leer_diario(ruta: Path = DIARIO) -> list[str]:
    conocidas = {normal(seccion): seccion for seccion in SECCIONES}
    filas: list[str] = []
    numeros: set[int] = set()
    for linea_num, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
        linea = linea.strip()
        if re.match(r"^\d+\s*\|", linea):
            raise ValueError(f"Línea {linea_num}: falta el delimitador inicial.")
        if not re.match(r"^\|\s*\d", linea):
            continue
        if not linea.endswith("|"):
            raise ValueError(f"Línea {linea_num}: falta el delimitador final.")
        celdas = [celda.strip().replace(r"\|", "|") for celda in re.split(r"(?<!\\)\|", linea[1:-1])]
        if len(celdas) != 4 or any(not celda for celda in celdas):
            raise ValueError(f"Línea {linea_num}: se esperan cuatro celdas no vacías.")
        if not celdas[0].isdigit():
            raise ValueError(f"Línea {linea_num}: el número de la fila no es válido.")
        numero = int(celdas[0])
        if numero in numeros:
            raise ValueError(f"Línea {linea_num}: número {numero} duplicado.")
        numeros.add(numero)
        seccion = conocidas.get(normal(celdas[3]))
        if seccion is None:
            raise ValueError(f"Línea {linea_num}: sección desconocida {celdas[3]!r}.")
        filas.append(seccion)
    if not filas:
        raise ValueError("El diario no contiene filas numeradas.")
    return filas


def secciones_readme(texto: str) -> list[tuple[str, list[str]]]:
    partes: list[tuple[str, list[str]]] = []
    cerca: str | None = None
    for linea in texto.splitlines():
        apertura = re.match(r"^\s*(`{3,}|~{3,})", linea)
        if apertura:
            marca = apertura.group(1)
            if cerca is None:
                cerca = marca
            elif marca[0] == cerca[0] and len(marca) >= len(cerca):
                cerca = None
            continue
        if cerca is not None:
            continue
        encabezado = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", linea)
        if encabezado:
            partes.append((normal(encabezado.group(1)), []))
        elif partes:
            partes[-1][1].append(linea)
    return partes


def faltan_secciones(texto: str, requeridas: list[str]) -> list[str]:
    partes = secciones_readme(texto)
    faltan = []
    for seccion in dict.fromkeys(requeridas):
        if normal(seccion) == "descripcion":
            introduccion = partes[0][1] if partes else []
            if len([linea for linea in introduccion if linea.strip()]) < 3:
                faltan.append(seccion)
        elif not any(normal(seccion) in titulo for titulo, _ in partes):
            faltan.append(seccion)
    return faltan


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diario", type=Path, default=DIARIO, help="Ruta del diario de fricción.")
    parser.add_argument("--readme", type=Path, help="README que se desea comprobar.")
    args = parser.parse_args(argv)
    try:
        filas = leer_diario(args.diario)
        texto_readme = args.readme.read_text(encoding="utf-8") if args.readme else None
    except (OSError, UnicodeError, ValueError) as error:
        print(f"No se pudo comprobar: {error}", file=sys.stderr)
        return 2
    cuentas = Counter(filas)
    for seccion, cantidad in sorted(cuentas.items(), key=lambda item: (-item[1], normal(item[0]))):
        print(f"{seccion:<22}{cantidad}")
    print(f"\n{len(filas)} fricciones en {len(cuentas)} secciones")
    if texto_readme is not None:
        faltantes = faltan_secciones(texto_readme, filas)
        for seccion in faltantes:
            print(f"FALTA la sección {seccion}")
        if faltantes:
            return 1
        print(f"{args.readme} contiene las {len(cuentas)} secciones comprobadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
