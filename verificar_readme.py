"""Comprueba ocho reglas del README de Friendly Flete."""

import argparse
import ast
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

from contar_friccion import faltan_secciones, normal, secciones_readme
from MODULO_03.Bloque_38 import buscar_secretos


RAIZ = Path(__file__).resolve().parent
README = RAIZ / "README.md"
REQUERIDAS = (
    "Requisitos", "Instalación", "Configuración", "Cómo arrancar", "Cómo comprobar",
    "Pruebas", "Decisiones", "Limitaciones", "Estructura", "Problemas frecuentes",
)
API = Path("MODULO_03/Bloque_38")
PYTHON_ENTORNO = ".venv/bin/python"


class Resultado(NamedTuple):
    codigo: str
    nombre: str
    ok: bool
    detalle: str


def cuerpo_de(texto: str, clave: str) -> str:
    seleccionada = False
    en_bloque = False
    lineas: list[str] = []
    for linea in texto.splitlines():
        if re.match(r"^\s*```", linea):
            en_bloque = not en_bloque
        if not en_bloque:
            titulo = re.match(r"^##\s+(.+?)\s*$", linea)
            if titulo:
                if seleccionada:
                    break
                seleccionada = normal(clave) in normal(titulo.group(1))
                continue
        if seleccionada:
            lineas.append(linea)
    return "\n".join(lineas)


def comandos_de(texto: str, seccion: str) -> list[list[str]]:
    cuerpo = cuerpo_de(texto, seccion)
    bloque = re.search(r"```(?:bash|sh)\s*\n(.*?)\n```", cuerpo, re.DOTALL)
    if not bloque:
        raise ValueError(f"{seccion}: falta un bloque de comandos bash.")
    comandos = []
    for linea in bloque.group(1).splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#"):
            comandos.append(shlex.split(linea))
    if not comandos:
        raise ValueError(f"{seccion}: el bloque de comandos está vacío.")
    return comandos


def archivo_local(raiz: Path, nombre: str) -> Path:
    ruta = (raiz / nombre).resolve()
    if not ruta.is_relative_to(raiz.resolve()) or not ruta.is_file():
        raise ValueError(f"no existe un archivo local válido: {nombre}")
    return ruta


def validar_comandos(texto: str, raiz: Path = RAIZ) -> tuple[list[list[str]], list[str], list[str]]:
    instalacion = comandos_de(texto, "instalación")
    pruebas = comandos_de(texto, "pruebas")
    arranque = comandos_de(texto, "cómo arrancar")
    if len(instalacion) != 2 or instalacion[0] != ["python3.14", "-m", "venv", ".venv"]:
        raise ValueError("instalación: se esperaba crear el entorno Python 3.14.")
    instalar = instalacion[1]
    if len(instalar) != 6 or instalar[:5] != [PYTHON_ENTORNO, "-m", "pip", "install", "-r"]:
        raise ValueError("instalación: comando de dependencias no permitido.")
    archivo_local(raiz, instalar[5])
    if len(pruebas) != 1:
        raise ValueError("pruebas: se esperaba un único comando.")
    prueba = pruebas[0]
    if prueba[:6] != [PYTHON_ENTORNO, "-m", "pytest", "-q", "-p", "no:cacheprovider"] or len(prueba) < 7:
        raise ValueError("pruebas: comando de pytest no permitido.")
    for nombre in prueba[6:]:
        if not nombre.endswith(".py"):
            raise ValueError(f"pruebas: selector no permitido: {nombre}")
        archivo_local(raiz, nombre)
    if len(arranque) != 1:
        raise ValueError("arranque: se esperaba un único comando local.")
    servidor = arranque[0]
    if (
        len(servidor) != 8 or servidor[:4] != [
            PYTHON_ENTORNO, "-m", "uvicorn", "MODULO_03.Bloque_38.servicio.main:app",
        ] or servidor[4:7] != ["--host", "127.0.0.1", "--port"]
        or not servidor[7].isdigit() or not 1 <= int(servidor[7]) <= 65535
    ):
        raise ValueError("arranque: comando de uvicorn no permitido.")
    archivo_local(raiz, "MODULO_03/Bloque_38/servicio/main.py")
    return instalacion, prueba, servidor


def secciones_presentes(texto: str) -> tuple[bool, str]:
    titulos = [titulo for titulo, _ in secciones_readme(texto)]
    faltan = [seccion for seccion in REQUERIDAS if not any(normal(seccion) in titulo for titulo in titulos)]
    if "Descripción" in faltan_secciones(texto, ["Descripción"]):
        faltan.insert(0, "Descripción inicial")
    return not faltan, "faltan: " + ", ".join(faltan) if faltan else "descripción y diez secciones presentes"


def nombres_de_entorno(codigo: str, archivo: Path) -> set[str]:
    arbol = ast.parse(codigo, filename=str(archivo))
    nombres = set()
    for nodo in ast.walk(arbol):
        argumento = None
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute):
            funcion = nodo.func
            es_getenv = isinstance(funcion.value, ast.Name) and funcion.value.id == "os" and funcion.attr == "getenv"
            es_environ_get = (
                funcion.attr == "get" and isinstance(funcion.value, ast.Attribute)
                and isinstance(funcion.value.value, ast.Name) and funcion.value.value.id == "os"
                and funcion.value.attr == "environ"
            )
            if es_getenv or es_environ_get:
                if not nodo.args:
                    raise ValueError(f"{archivo}: no se puede determinar la variable de entorno")
                argumento = nodo.args[0]
        elif (
            isinstance(nodo, ast.Subscript) and isinstance(nodo.value, ast.Attribute)
            and isinstance(nodo.value.value, ast.Name) and nodo.value.value.id == "os"
            and nodo.value.attr == "environ"
        ):
            argumento = nodo.slice
        if argumento is not None:
            if not isinstance(argumento, ast.Constant) or not isinstance(argumento.value, str):
                raise ValueError(f"{archivo}: nombre de variable de entorno dinámico")
            nombres.add(argumento.value)
    return nombres


def variables(texto: str, raiz: Path = RAIZ) -> tuple[bool, str]:
    ejemplo = (raiz / API / ".env.example").read_text(encoding="utf-8")
    compose = (raiz / API / "compose.yaml").read_text(encoding="utf-8")
    declaradas = set(re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.MULTILINE))
    compose_vars = set(re.findall(r"^ {6}([A-Z][A-Z0-9_]*):", compose, re.MULTILINE))
    archivos = sorted((raiz / API / "servicio").glob("*.py")) + [raiz / API / "interfaz/app.py"]
    if not declaradas or not archivos or not compose_vars:
        return False, "faltan variables declaradas o archivos de configuración"
    leidas: set[str] = set()
    for archivo in archivos:
        codigo = archivo.read_text(encoding="utf-8")
        try:
            leidas.update(nombres_de_entorno(codigo, archivo))
        except (ValueError, SyntaxError) as error:
            return False, f"no se pudo analizar {archivo}: {error}"
    cuerpo = cuerpo_de(texto, "configuración")
    lineas = {
        nombre: linea for linea in cuerpo.splitlines()
        for nombre in re.findall(r"`([A-Z][A-Z0-9_]+)`", linea)
    }
    problemas = []
    for nombre in sorted(leidas - declaradas - compose_vars):
        problemas.append(f"{nombre} se lee pero no está declarado")
    for nombre in sorted((declaradas | leidas) - set(lineas)):
        problemas.append(f"{nombre} no está documentada")
    for nombre in sorted(set(lineas) - declaradas - leidas - compose_vars):
        problemas.append(f"{nombre} no aparece en la configuración")
    for nombre, linea in sorted(lineas.items()):
        if not re.search(r"\((secreto|configuracion)\)", normal(linea)):
            problemas.append(f"{nombre} no indica su tipo")
    return not problemas, "; ".join(problemas) if problemas else f"{len(lineas)} variables documentadas"


def comandos_validos(texto: str, raiz: Path = RAIZ) -> tuple[bool, str]:
    try:
        instalacion, _, servidor = validar_comandos(texto, raiz)
    except ValueError as error:
        return False, str(error)
    return True, f"{len(instalacion) + 2} comandos locales comprobados; puerto {servidor[-1]}"


def rutas_validas(texto: str, raiz: Path = RAIZ) -> tuple[bool, str]:
    rutas = re.findall(r"\[[^\]]+\]\(([^)]+)\)", texto)
    rutas += [
        contenido for contenido in re.findall(r"`([^`\s]+)`", texto)
        if contenido.startswith(("MODULO_03/", "docs/")) or re.fullmatch(r"[\w-]+\.py", contenido)
    ]
    rutas = [ruta for ruta in rutas if not ruta.startswith(("http://", "https://", "#"))]
    if not rutas:
        return False, "el README no cita rutas del proyecto"
    problemas = []
    for nombre in rutas:
        ruta = (raiz / nombre).resolve()
        if not ruta.is_relative_to(raiz.resolve()) or not ruta.exists():
            problemas.append(nombre)
    return not problemas, f"rutas inexistentes: {', '.join(sorted(set(problemas)))}" if problemas else f"{len(rutas)} rutas existentes"


def puertos(texto: str, raiz: Path = RAIZ) -> tuple[bool, str]:
    compose = (raiz / API / "compose.yaml").read_text(encoding="utf-8")
    publicados = set(re.findall(r'127\.0\.0\.1:(\d+):\d+', compose))
    citados = set(re.findall(r"127\.0\.0\.1:(\d+)", texto))
    if not publicados:
        return False, "no se encontraron puertos publicados en Compose"
    faltan, sobran = publicados - citados, citados - publicados
    if faltan or sobran:
        return False, f"faltan: {sorted(faltan)}; no coinciden con Compose: {sorted(sobran)}"
    return True, f"puertos publicados: {', '.join(sorted(publicados))}"


def sin_secretos(texto: str) -> tuple[bool, str]:
    hallazgos = buscar_secretos.buscar_en_texto(texto, Path("README.md"))
    return not hallazgos, f"posibles secretos en {', '.join(hallazgos)}" if hallazgos else "sin coincidencias conocidas"


def version_python(texto: str, raiz: Path = RAIZ) -> tuple[bool, str]:
    docker = (raiz / API / "Dockerfile").read_text(encoding="utf-8")
    imagen = re.search(r"^FROM\s+python:(\d+\.\d+)", docker, re.MULTILINE)
    if not imagen:
        return False, "no se encontró una imagen Python con versión"
    version = imagen.group(1)
    citadas = set(re.findall(r"Python\s+(\d+\.\d+)", texto))
    return version in citadas, f"imagen: Python {version}; README: {', '.join(sorted(citadas)) or 'sin versión'}"


def pruebas_ejecutan(texto: str, raiz: Path = RAIZ) -> tuple[bool, str]:
    try:
        _, prueba, _ = validar_comandos(texto, raiz)
        entorno = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        resultado = subprocess.run(prueba, cwd=raiz, env=entorno, capture_output=True, text=True, timeout=120)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        return False, str(error)
    lineas = (resultado.stdout + resultado.stderr).strip().splitlines()
    detalle = lineas[-1] if lineas else "sin salida"
    return resultado.returncode == 0, f"código {resultado.returncode}: {detalle}"


def verificar(texto: str, raiz: Path = RAIZ) -> list[Resultado]:
    reglas = [
        ("README-1", "secciones", lambda: secciones_presentes(texto)),
        ("README-2", "variables", lambda: variables(texto, raiz)),
        ("README-3", "comandos", lambda: comandos_validos(texto, raiz)),
        ("README-4", "rutas", lambda: rutas_validas(texto, raiz)),
        ("README-5", "puertos", lambda: puertos(texto, raiz)),
        ("README-6", "secretos", lambda: sin_secretos(texto)),
        ("README-7", "Python", lambda: version_python(texto, raiz)),
        ("README-8", "pruebas", lambda: pruebas_ejecutan(texto, raiz)),
    ]
    resultados = []
    for codigo, nombre, regla in reglas:
        try:
            ok, detalle = regla()
        except (OSError, UnicodeError) as error:
            ok, detalle = False, f"no se pudo leer: {error}"
        resultados.append(Resultado(codigo, nombre, ok, detalle))
    return resultados


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", type=Path, default=README)
    args = parser.parse_args(argv)
    try:
        texto = args.readme.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"No se pudo leer el README: {error}", file=sys.stderr)
        return 2
    resultados = verificar(texto)
    for r in resultados:
        print(f"{'PASA' if r.ok else 'FALLA':5} {r.codigo} {r.nombre} -> {r.detalle}")
    pasan = sum(r.ok for r in resultados)
    print(f"\n{pasan} de {len(resultados)} comprobaciones cumplidas")
    return 0 if pasan == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
