"""Comprueba el plan y las pruebas parciales del Bloque 39."""

import ast
import os
import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
PLAN = RAIZ / "MODULO_03/Bloque_39/docs/pruebas_parciales.md"
COLUMNAS = ("Componente", "Entrada", "Salida", "Doble", "Archivo", "Defecto introducido", "Detectado")
PROHIBIDO = {
    r"^\s*(?:import|from)\s+(?:httpx\w*|requests|socket|urllib|subprocess|docker)\b": "red, procesos o Docker",
    r"\bTestClient\b": "cliente HTTP",
    r"\bservicio\.main\b|from\s+\S*servicio\s+import\s+.*\bmain\b": "aplicación completa",
    r"\bos\.environ\b|\bos\.getenv\b|\bdotenv\b": "acceso directo al entorno",
}


def filas_del_plan() -> list[dict[str, str]]:
    filas = []
    encabezado = False
    for linea in PLAN.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        if not encabezado:
            if tuple(celdas) != COLUMNAS:
                raise ValueError("el encabezado del plan no tiene las siete columnas esperadas")
            encabezado = True
        elif all(celda and set(celda) <= set("-: ") for celda in celdas):
            continue
        elif len(celdas) != len(COLUMNAS):
            raise ValueError("una fila del plan no tiene siete columnas")
        else:
            filas.append(dict(zip(COLUMNAS, celdas)))
    if not encabezado:
        raise ValueError("no existe la tabla de componentes")
    return filas


def ruta_prueba(fila: dict[str, str]) -> Path:
    ruta = (RAIZ / fila["Archivo"]).resolve()
    if not ruta.is_relative_to(RAIZ / "MODULO_03/Bloque_39/Tests/parciales"):
        raise ValueError(f"{fila['Componente']}: archivo fuera de pruebas parciales")
    return ruta


def plan_completo(filas: list[dict[str, str]]) -> tuple[bool, str]:
    if len(filas) < 4:
        return False, f"{len(filas)} componentes; se requieren al menos 4"
    problemas = []
    for fila in filas:
        if any(not fila[columna] for columna in COLUMNAS[:5]):
            problemas.append(f"{fila['Componente']}: faltan campos")
        elif not ruta_prueba(fila).is_file():
            problemas.append(f"{fila['Componente']}: archivo inexistente")
    if len({fila["Componente"] for fila in filas}) != len(filas):
        problemas.append("hay componentes repetidos")
    if len({fila["Archivo"] for fila in filas}) != len(filas):
        problemas.append("cada componente debe tener su propio archivo")
    return (False, "; ".join(problemas)) if problemas else (True, f"{len(filas)} componentes con sus archivos")


def pruebas_suficientes(filas: list[dict[str, str]]) -> tuple[bool, str]:
    problemas = []
    for fila in filas:
        archivo = ruta_prueba(fila)
        if not archivo.is_file():
            problemas.append(f"{archivo.name}: archivo inexistente")
            continue
        try:
            arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        except SyntaxError as error:
            problemas.append(f"{archivo.name}: error de sintaxis en línea {error.lineno}")
            continue
        nombres = [
            nodo.name for nodo in arbol.body
            if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)) and nodo.name.startswith("test_")
        ]
        if len(nombres) < 3 or not any(nombre.startswith("test_contrato") for nombre in nombres):
            problemas.append(f"{archivo.name}: se requieren 3 pruebas y una de contrato")
    if not filas:
        problemas.append("el plan no contiene archivos")
    return (False, "; ".join(problemas)) if problemas else (True, f"{len(filas)} archivos con 3+ pruebas y contrato")


def pruebas_aisladas(filas: list[dict[str, str]]) -> tuple[bool, str]:
    problemas = []
    for fila in filas:
        archivo = ruta_prueba(fila)
        if not archivo.is_file():
            problemas.append(f"{archivo.name}: archivo inexistente")
            continue
        for numero, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1):
            for patron, motivo in PROHIBIDO.items():
                if re.search(patron, linea):
                    problemas.append(f"{archivo.name}:{numero}: {motivo}")
    if not filas:
        problemas.append("el plan no contiene archivos")
    return (False, "; ".join(problemas)) if problemas else (True, "sin red, Docker ni acceso directo al entorno")


def pruebas_pasan(filas: list[dict[str, str]]) -> tuple[bool, str]:
    problemas = []
    total = 0
    entorno = os.environ.copy()
    entorno.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(RAIZ))
    for fila in filas:
        archivo = ruta_prueba(fila)
        if not archivo.is_file():
            problemas.append(f"{archivo.name}: archivo inexistente")
            continue
        resultado = subprocess.run(
            [sys.executable, "-m", "pytest", str(archivo), "-q", "--tb=no", "-p", "no:cacheprovider"],
            cwd=RAIZ, env=entorno, capture_output=True, text=True, timeout=60,
        )
        resumen = resultado.stdout.strip().splitlines()
        ultima_linea = resumen[-1] if resumen else resultado.stderr.strip() or "sin resultado"
        aprobadas = re.search(r"(\d+) passed", ultima_linea)
        cantidad = int(aprobadas.group(1)) if aprobadas else 0
        if resultado.returncode != 0 or cantidad < 3:
            problemas.append(f"{archivo.name}: {ultima_linea}")
        total += cantidad
    if not filas:
        problemas.append("el plan no contiene archivos")
    return (False, "; ".join(problemas)) if problemas else (True, f"pasan {total} pruebas")


def defectos_detectados(filas: list[dict[str, str]]) -> tuple[bool, str]:
    problemas = [
        f"{fila['Componente']}: falta defecto o detección"
        for fila in filas
        if not fila["Defecto introducido"] or fila["Detectado"].lower() not in ("sí", "si")
    ]
    if not filas:
        problemas.append("el plan no contiene filas")
    return (False, "; ".join(problemas)) if problemas else (True, f"{len(filas)} defectos detectados")


def ejecutar() -> bool:
    comprobaciones = (
        ("PAR-1", "plan con componentes y archivos", plan_completo),
        ("PAR-2", "3+ pruebas y una de contrato", pruebas_suficientes),
        ("PAR-3", "pruebas aisladas", pruebas_aisladas),
        ("PAR-4", "las pruebas pasan", pruebas_pasan),
        ("PAR-5", "cada defecto fue detectado", defectos_detectados),
    )
    try:
        filas = filas_del_plan()
    except (OSError, ValueError) as error:
        for identificador, descripcion, _ in comprobaciones:
            print(f"FALLA {identificador} {descripcion} -> {error}")
        print("\n0 de 5 comprobaciones cumplidas")
        return False
    cumplidas = 0
    for identificador, descripcion, comprobar in comprobaciones:
        try:
            ok, evidencia = comprobar(filas)
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            ok, evidencia = False, str(error)
        print(f"{'PASA' if ok else 'FALLA'} {identificador} {descripcion} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
