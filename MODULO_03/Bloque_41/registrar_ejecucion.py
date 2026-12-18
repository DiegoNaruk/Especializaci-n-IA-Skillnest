"""Registra una ejecución de Friendly Flete sin sobrescribir las notas manuales."""

import argparse
import datetime
import json
import os
import platform
import re
import shlex
import subprocess
import sys
from pathlib import Path

import httpx2

from MODULO_03.Bloque_38.buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from MODULO_03.Bloque_40 import ejecutar_escenarios as ee
from MODULO_03.Bloque_40 import verificar_ejecucion as verificador


RAIZ = Path(__file__).resolve().parents[2]
REGISTRO = Path(__file__).resolve().parent / "docs" / "registro_ejecucion.md"
COMPOSE = "MODULO_03/Bloque_38/compose.yaml"
PROYECTO = "friendly-flete-bloque41"
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"
PRUEBAS = (
    "MODULO_03/Bloque_40/test_ejecutar_escenarios.py",
    "MODULO_03/Bloque_40/test_verificar_ejecucion.py",
    "MODULO_03/Bloque_39/Tests",
    "MODULO_03/Bloque_36/tests/test_api.py",
    "MODULO_03/Bloque_38/servicio/test_servicio.py",
    "MODULO_03/Bloque_38/servicio/test_respaldo.py",
    "MODULO_03/Bloque_38/test_interfaz.py",
    "MODULO_03/Bloque_41/test_registrar_ejecucion.py",
)
COMPONENTES = (
    ("Interfaz web", "real", "Aplicación HTTP en contenedor"),
    ("API", "real", "FastAPI en contenedor"),
    ("Lógica de cotización", "simulado", "Reglas y tarifario local de prueba"),
    ("Estado de envíos", "simulado", "Pedido de ejemplo en memoria"),
    ("Recuperación RAG", "no usada", "La composición no utiliza recuperación RAG"),
)
PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Describe lo observado durante la ejecución.

## Qué no se probó

[COMPLETAR] Indica los límites de esta ejecución.

## Siguiente paso

[COMPLETAR] Escribe una acción concreta.
"""


def comando(*args: str, env: dict[str, str] | None = None) -> str:
    resultado = subprocess.run(
        args, cwd=RAIZ, capture_output=True, text=True, env=env, check=False, timeout=60
    )
    if resultado.returncode:
        raise RuntimeError(f"No se pudo ejecutar {args[0]} (código {resultado.returncode}).")
    return resultado.stdout.strip()


def commit_del_codigo() -> str:
    commit = comando("git", "rev-parse", "HEAD")
    ruta_registro = REGISTRO.relative_to(RAIZ).as_posix()
    cambios = comando(
        "git", "status", "--porcelain", "--untracked-files=all",
        "--", ".", f":(exclude){ruta_registro}",
    )
    estado = "con cambios sin confirmar" if cambios else "sin cambios"
    return f"{commit} ({estado})"


def imagenes(proyecto: str) -> list[str]:
    salida = comando(
        "docker", "compose", "-p", proyecto, "-f", COMPOSE,
        "ps", "--format", "json",
    )
    if not salida:
        raise RuntimeError("La composición no tiene servicios en ejecución.")
    try:
        contenido = json.loads(salida)
        filas = contenido if isinstance(contenido, list) else [contenido]
    except json.JSONDecodeError:
        filas = [json.loads(linea) for linea in salida.splitlines() if linea.strip()]
    if not all(isinstance(fila, dict) for fila in filas):
        raise ValueError("Docker devolvió una lista de servicios inválida.")
    servicios = {fila.get("Service"): fila for fila in filas}
    if len(filas) != 2 or set(servicios) != {"api", "interfaz"}:
        raise RuntimeError("La composición debe tener la API y la interfaz en ejecución.")
    resultado = []
    for servicio in ("api", "interfaz"):
        fila = servicios[servicio]
        if fila.get("State") != "running" or fila.get("Health") != "healthy":
            raise RuntimeError(f"El servicio {servicio} no está sano.")
        if not isinstance(fila.get("ID"), str) or not isinstance(fila.get("Image"), str):
            raise ValueError(f"Faltan datos de imagen o contenedor para {servicio}.")
        identificador = comando(
            "docker", "inspect", "--format", "{{.Image}}", fila["ID"]
        )
        resultado.append(f"{servicio}: {fila['Image']} ({identificador}, healthy)")
    return resultado


def pruebas() -> tuple[int, int, int]:
    entorno = os.environ.copy()
    entorno.update(
        PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        MODELO="simulado", PERMITIR_RESPALDO="0", GEMINI_API_KEY="",
    )
    resultado = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *PRUEBAS],
        cwd=RAIZ, capture_output=True, text=True, env=entorno, check=False, timeout=180,
    )
    if resultado.returncode not in (0, 1):
        raise RuntimeError(f"pytest no completó la ejecución (código {resultado.returncode}).")
    texto = resultado.stdout + resultado.stderr
    aprobadas = re.search(r"\b(\d+) passed\b", texto)
    fallidas = re.search(r"\b(\d+) failed\b", texto)
    omitidas = re.search(r"\b(\d+) skipped\b", texto)
    if not aprobadas and not fallidas:
        raise RuntimeError("No se pudieron leer los resultados de pytest.")
    if resultado.returncode == 1 and not fallidas:
        raise RuntimeError("pytest informó un fallo sin un resumen interpretable.")
    return (
        int(aprobadas.group(1)) if aprobadas else 0,
        int(fallidas.group(1)) if fallidas else 0,
        int(omitidas.group(1)) if omitidas else 0,
    )


def modelo_en_salud(cliente: httpx2.Client) -> tuple[str, str]:
    respuesta = cliente.get(ee.DESTINOS["api"] + "/salud")
    respuesta.raise_for_status()
    datos = respuesta.json()
    if not isinstance(datos, dict):
        raise ValueError("La API no informó un motor activo válido.")
    modelo = datos.get("modelo_activo")
    if not isinstance(modelo, str) or modelo not in {"simulado", "respaldo", "real"}:
        raise ValueError("La API no informó un motor activo válido.")
    if modelo == "respaldo":
        motivo = datos.get("motivo")
        if not isinstance(motivo, str) or not motivo.strip():
            raise ValueError("La API no informó el motivo del respaldo.")
        motivo = motivo.replace("|", r"\|").replace("\n", " ")
        return modelo, f"Reglas simuladas; {motivo}"
    if modelo == "simulado":
        return modelo, "Motor de reglas simuladas; no utiliza un modelo generativo"
    return modelo, "Motor real declarado por la API"


def zona_automatica(proyecto: str) -> str:
    imagenes_activas = imagenes(proyecto)
    with httpx2.Client(timeout=10, trust_env=False) as cliente:
        disponible, detalle = verificador.solucion_responde(cliente)
        if not disponible:
            raise RuntimeError(f"La solución no responde correctamente: {detalle}.")
        modelo, detalle_modelo = modelo_en_salud(cliente)
        resultados = ee.correr(cliente, "interfaz")
    if len(resultados) != len(ee.ESCENARIOS):
        raise RuntimeError("La ejecución no devolvió todos los escenarios.")
    if any(resultado["estado"] == 0 for resultado in resultados):
        raise RuntimeError("La solución dejó de responder durante los escenarios.")
    pasan, fallan, omitidas = pruebas()
    filas = verificador.leer_bitacora()
    valida, detalle = verificador.bitacora_completa(filas)
    if not valida:
        raise ValueError(f"Bitácora inválida: {detalle}.")
    conservadas = sum(fila["Decisión"].lower() == "conservar" for fila in filas)
    cumplidos = sum(not resultado["motivos"] for resultado in resultados)
    fecha = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    lineas = [
        "## Ejecución", "", "| Campo | Valor |", "|---|---|",
        f"| Fecha (UTC) | {fecha} |",
        f"| Commit y estado del repositorio | {commit_del_codigo()} |",
        f"| Python (anfitrión) | {platform.python_version()} |",
        f"| Proyecto Compose | {proyecto} |",
        f"| Imágenes de los contenedores | {'; '.join(imagenes_activas)} |",
        "| Comando | `python -m MODULO_03.Bloque_41.registrar_ejecucion"
        f" --proyecto {shlex.quote(proyecto)}` |",
        "", "## Componentes", "", "| Componente | Modo | Detalle |", "|---|---|---|",
    ]
    lineas.extend(f"| {nombre} | {modo} | {detalle} |" for nombre, modo, detalle in COMPONENTES)
    lineas.append(f"| Motor de respuestas | {modelo} | {detalle_modelo} |")
    lineas.extend([
        "", "## Resultados", "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos por la interfaz.",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan, {omitidas} omitidas.",
        f"- Ajustes: {len(filas)} iteraciones, {conservadas} conservadas "
        "([bitácora](../../Bloque_40/docs/bitacora_ajustes.md)).",
        "", "| Escenario | Categoría | Resultado |", "|---|---|---|",
    ])
    for resultado in resultados:
        veredicto = "; ".join(resultado["motivos"]) if resultado["motivos"] else "pasa"
        veredicto = veredicto.replace("|", r"\|").replace("\n", " ")
        lineas.append(f"| {resultado['id']} | {resultado['categoria']} | {veredicto} |")
    return "\n".join(lineas)


def armar(zona: str, previo: str) -> str:
    if not previo:
        return f"# Registro de ejecución\n\n{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"
    if previo.count(INICIO) != 1 or previo.count(FIN) != 1:
        raise ValueError("El registro existente debe tener exactamente un par de marcas automáticas.")
    if previo.index(INICIO) > previo.index(FIN):
        raise ValueError("Las marcas automáticas están en orden incorrecto.")
    antes, resto = previo.split(INICIO, 1)
    _, despues = resto.split(FIN, 1)
    return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"


def registrar(proyecto: str) -> None:
    previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    texto = armar(zona_automatica(proyecto), previo)
    if CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto):
        raise ValueError("El registro tiene forma de secreto: no se escribió.")
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(texto, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proyecto", default=PROYECTO, help="Nombre del proyecto Docker Compose.")
    args = parser.parse_args()
    try:
        registrar(args.proyecto)
    except (OSError, UnicodeError, ValueError, RuntimeError, subprocess.SubprocessError, httpx2.HTTPError) as error:
        print(f"No se pudo generar el registro: {error}", file=sys.stderr)
        return 1
    print(f"Registro escrito en {REGISTRO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
