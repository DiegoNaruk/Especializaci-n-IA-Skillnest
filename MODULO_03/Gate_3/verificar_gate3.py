"""Reúne evidencia del Gate 3; la nota es orientativa, no una evaluación oficial."""

import argparse
import datetime
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import uuid
from pathlib import Path
from typing import NamedTuple

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from MODULO_03.Gate_3.rubrica_gate3 import CRITERIOS, ENTREGABLES, NO_COMPENSABLES, UMBRAL

INFORME = Path(__file__).resolve().parent / "docs" / "gate3.md"
PY = sys.executable
GATE = "MODULO_03/Gate_3"
SUITE = (
    "MODULO_03/Bloque_38/servicio/test_servicio.py", "MODULO_03/Bloque_43/tests",
    "MODULO_03/Bloque_45/test_decisiones.py", f"{GATE}/tests/parciales",
)
FUENTES = {
    "ficha": [PY, "MODULO_03/Bloque_34/verificar_ficha_completa.py"],
    "decisiones": [PY, "-m", "MODULO_03.Bloque_45.verificar_decisiones"],
    "frio": [PY, "probar_en_frio.py"],
    "demo": [PY, f"{GATE}/ensayo_demo.py"],
    "respaldo": [PY, f"{GATE}/ensayo_demo.py", "--comprobar"],
    "mitigaciones": [PY, "-m", "MODULO_03.Bloque_43.verificar_mitigaciones"],
    "servicio": [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", SUITE[0]],
    "api_md": [PY, "generar_api_md.py", "--comprobar"],
    "dockerfile": [PY, "MODULO_03/Bloque_37/verificar_dockerfile.py", "MODULO_03/Bloque_38/Dockerfile"],
    "compose": [PY, "MODULO_03/Bloque_38/verificar_entrega.py"],
    "pytest": [PY, "-m", "pytest", "-q", "--import-mode=importlib", "-p", "no:cacheprovider", *SUITE],
    "matriz": [PY, "-m", "MODULO_03.Bloque_42.verificar_matriz"],
    "parciales": [PY, "-m", "MODULO_03.Bloque_39.verificar_parciales"],
    "riesgos": [PY, "-m", "MODULO_03.Bloque_43.verificar_riesgos"],
    "secretos": [PY, "-c", (
        "from MODULO_03.Bloque_38.buscar_secretos import archivos_limpios; "
        "ok, detalle = archivos_limpios(); print(detalle); raise SystemExit(0 if ok else 1)"
    )],
    "registro": [PY, "-m", "MODULO_03.Bloque_41.verificar_registro"],
    "readme": [PY, "verificar_readme.py"],
    "transferencia": [PY, "verificar_transferencia.py"],
    "guion": [PY, f"{GATE}/medir_guion.py"],
    "ejecucion": [PY, "-m", "MODULO_03.Bloque_40.verificar_ejecucion"],
}


class Evidencia(NamedTuple):
    cumplidas: int
    total: int
    detalle: str


def leer_cifras(salida: str, codigo: int, es_pytest: bool = False) -> tuple[int, int]:
    if es_pytest:
        cuentas = {k: sum(map(int, re.findall(rf"(\d+) {k}\b", salida))) for k in ("passed", "failed", "error", "errors")}
        cumplidas = cuentas["passed"]
        total = sum(cuentas.values())
    else:
        resumen = re.findall(r"(\d+) de (\d+) (?:comprobaciones|reglas|pasos)", salida)
        limites = re.search(r"(\d+) pasan, (\d+) límite\(s\), (\d+) fallan; total (\d+)", salida)
        if limites:
            cumplidas, limitadas, fallidas, total = map(int, limites.groups())
            if cumplidas + limitadas + fallidas != total:
                raise ValueError("resumen de mitigaciones inconsistente")
        elif resumen:
            cumplidas, total = map(int, resumen[-1])
        else:
            cumplidas, total = (1, 1) if codigo == 0 else (0, 1)
    if total < 1 or cumplidas > total:
        return 0, 1
    if codigo != 0 and cumplidas == total:
        total += 1
    return cumplidas, total


def correr_fuente(nombre: str) -> Evidencia:
    orden = FUENTES[nombre]
    try:
        resultado = subprocess.run(
            orden, cwd=RAIZ, capture_output=True, text=True, timeout=300,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"},
        )
    except (OSError, subprocess.SubprocessError) as error:
        return Evidencia(0, 1, f"no se pudo ejecutar: {type(error).__name__}: {error}")
    salida = resultado.stdout + resultado.stderr
    try:
        cumplidas, total = leer_cifras(salida, resultado.returncode, "pytest" in orden)
    except ValueError as error:
        return Evidencia(0, 1, str(error))
    texto_detalle = resultado.stdout if resultado.returncode == 0 and resultado.stdout.strip() else salida
    lineas = [linea.strip() for linea in texto_detalle.splitlines() if linea.strip()]
    causas = [linea for linea in lineas if linea.startswith(("FALLA", "FAILED", "ERROR", "LIMITE"))]
    detalle = causas[0] if causas else (lineas[-1] if lineas else f"código {resultado.returncode}")
    return Evidencia(cumplidas, total, detalle[:250])


def puntuar(resultados: dict[str, Evidencia]) -> list[tuple[str, str, int, float, str]]:
    filas = []
    for identificador, nombre, peso, fuentes in CRITERIOS:
        fracciones = [resultados[f].cumplidas / resultados[f].total if f in resultados else 0 for f in fuentes]
        detalle = ", ".join(
            f"{f} {resultados[f].cumplidas}/{resultados[f].total}" if f in resultados else f"{f} pendiente"
            for f in fuentes
        )
        filas.append((identificador, nombre, peso, peso * sum(fracciones) / len(fuentes), detalle))
    return filas


def estados_no_compensables(resultados: dict[str, Evidencia]) -> dict[str, str]:
    estados = {}
    for identificador, _, fuentes in NO_COMPENSABLES:
        fallan = [f for f in fuentes if f in resultados and resultados[f].cumplidas != resultados[f].total]
        faltan = [f for f in fuentes if f not in resultados]
        if fallan:
            estados[identificador] = "falla: " + ", ".join(fallan)
        elif faltan:
            estados[identificador] = "pendiente: " + ", ".join(faltan)
        elif identificador == "NC-1":
            estados[identificador] = "pendiente: verificar que las imágenes usadas correspondan al código actual"
        elif identificador == "NC-3":
            estados[identificador] = "pendiente: demostración ante evaluador"
        elif identificador == "NC-4":
            estados[identificador] = "pendiente: confirmar origen simulado del corpus; escaneo limitado"
        else:
            estados[identificador] = "comprobaciones automáticas cumplidas"
    return estados


def decidir(puntaje: float, estados: dict[str, str], pendientes: list[str]) -> tuple[str, str]:
    fallan = [i for i, estado in estados.items() if estado.startswith("falla")]
    if fallan:
        return "NO APRUEBA", "fallan criterios no compensables: " + ", ".join(fallan)
    if puntaje < UMBRAL and not pendientes:
        return "NO APRUEBA", f"puntaje inferior a {UMBRAL}"
    if pendientes or any(estado.startswith("pendiente") for estado in estados.values()):
        return "PROVISIONAL", "faltan fuentes o confirmaciones humanas"
    return "APRUEBA", "comprobaciones automáticas completas"


def nota(puntaje: float) -> float:
    return 1 + 3 * puntaje / UMBRAL if puntaje < UMBRAL else 4 + 3 * (puntaje - UMBRAL) / (100 - UMBRAL)


def entregables_que_faltan() -> list[str]:
    return [f"{nombre}: {ruta}" for nombre, rutas in ENTREGABLES for ruta in rutas if not (RAIZ / ruta).is_file()]


def puertos_libres() -> bool:
    for puerto in (18000, 18080):
        with socket.socket() as sock:
            try:
                sock.bind(("127.0.0.1", puerto))
            except OSError:
                return False
    return True


def fuentes_docker() -> dict[str, Evidencia]:
    if not puertos_libres():
        return {"stack": Evidencia(0, 1, "puertos 18000 o 18080 ocupados; no se tocó el proceso existente")}
    proyecto = "gate3-" + uuid.uuid4().hex[:12]
    orden = ["docker", "compose", "-p", proyecto, "-f", str(RAIZ / "MODULO_03/Bloque_38/compose.yaml")]
    entorno = {**os.environ, "MODELO": "simulado", "PERMITIR_RESPALDO": "0", "GEMINI_API_KEY": ""}
    resultados = {}
    iniciado = False
    try:
        iniciado = True
        proceso = subprocess.run(
            [*orden, "up", "-d", "--no-build", "--pull", "never", "--wait", "--wait-timeout", "90"],
            cwd=RAIZ, env=entorno, capture_output=True, text=True, timeout=120,
        )
        if proceso.returncode:
            detalle = (proceso.stderr or proceso.stdout).strip().splitlines()
            resultados["stack"] = Evidencia(0, 1, "inicio falló: " + (detalle[-1] if detalle else "sin detalle"))
        else:
            resultados["stack"] = Evidencia(1, 1, "servicios sanos con imágenes locales existentes; no comprueba su vigencia")
            resultados["ejecucion"] = correr_fuente("ejecucion")
    except (OSError, subprocess.SubprocessError) as error:
        resultados["stack"] = Evidencia(0, 1, f"Docker: {type(error).__name__}: {error}")
    finally:
        if iniciado:
            try:
                baja = subprocess.run(
                    [*orden, "down", "--remove-orphans"], cwd=RAIZ, env=entorno,
                    capture_output=True, text=True, timeout=60,
                )
                if baja.returncode:
                    resultados["stack"] = Evidencia(0, 1, f"falló la limpieza del proyecto aislado {proyecto}: {baja.stderr.strip()}")
            except (OSError, subprocess.SubprocessError) as error:
                resultados["stack"] = Evidencia(0, 1, f"falló la limpieza del proyecto aislado {proyecto}: {error}")
    return resultados


def generar_informe(resultados: dict[str, Evidencia], filas: list, estados: dict[str, str], veredicto: tuple[str, str], pendientes: list[str]) -> str:
    puntaje = sum(fila[3] for fila in filas)
    datos = {clave: list(valor) for clave, valor in sorted(resultados.items())}
    huella = hashlib.sha256(json.dumps(datos, ensure_ascii=True, sort_keys=True).encode()).hexdigest()[:12]
    lineas = [
        "# Informe del Gate 3", "", f"Fecha: {datetime.date.today().isoformat()}",
        f"Huella de evidencia: {huella}", f"Puntaje orientativo: {puntaje:.1f} de 100; umbral {UMBRAL}",
        f"Nota orientativa: {nota(puntaje):.1f}; no es una calificación oficial",
        f"Resultado: {veredicto[0]} — {veredicto[1]}", "",
        "Las fuentes pendientes aportan cero a la estimación; no son una medición de fracaso.", "",
        "## Criterios", "", "| ID | Criterio | Peso | Puntos | Fuentes |", "|---|---|---:|---:|---|",
    ]
    for identificador, nombre, peso, puntos, detalle in filas:
        lineas.append(f"| {identificador} | {nombre} | {peso} | {puntos:.1f} | {detalle} |")
    lineas += ["", "## Fuentes ejecutadas", "", "| Fuente | Resultado | Detalle |", "|---|---|---|"]
    for fuente, r in sorted(resultados.items()):
        detalle = r.detalle.replace("|", r"\|").replace("\n", " ")
        lineas.append(f"| {fuente} | {r.cumplidas}/{r.total} | {detalle} |")
    lineas += ["", "## No compensables propuestos", "", "| ID | Criterio | Estado |", "|---|---|---|"]
    for identificador, nombre, _ in NO_COMPENSABLES:
        lineas.append(f"| {identificador} | {nombre} | {estados[identificador]} |")
    lineas += ["", "## Entregables", ""]
    lineas += [f"- {nombre}: " + ", ".join(f"`{ruta}`" for ruta in rutas) for nombre, rutas in ENTREGABLES]
    lineas += [
        "", "## Pendientes y límites", "",
        "- Fuentes no ejecutadas o que necesitan evaluación: " + (", ".join(pendientes) or "ninguna"),
        "- Los criterios no compensables son una propuesta pendiente de validación institucional.",
        "- La presentación en vivo, el origen de los datos y la claridad del guion requieren revisión humana.",
        "- La API no integra un modelo real, RAG ni las defensas experimentales; la evidencia de IA no acredita esa integración.",
        "- Docker usa imágenes locales existentes sin reconstruirlas; no demuestra que correspondan al código actual.",
        "- El tiempo de demo es estimado; falta el ensayo humano con cronómetro.",
        "- La prueba en frío usa el último commit, no los cambios locales, y crea un entorno e instala dependencias.",
    ]
    return "\n".join(lineas) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--con-docker", action="store_true", help="Prueba imágenes locales en un proyecto Compose aislado.")
    parser.add_argument("--con-frio", action="store_true", help="Clona el último commit e instala sus dependencias.")
    parser.add_argument("--escribir", action="store_true", help="Guarda el informe.")
    args = parser.parse_args()
    faltan = entregables_que_faltan()
    for falta in faltan:
        print(f"FALTA {falta}")
    if faltan:
        print("No se puede evaluar sin los entregables requeridos.")
        return 1
    resultados: dict[str, Evidencia] = {}
    pendientes = ["integracion_ia", "presentación en vivo", "origen del corpus"]
    if not args.con_frio:
        pendientes.append("frio")
    if not args.con_docker:
        pendientes.extend(("stack", "ejecucion"))
    else:
        pendientes.append("vigencia de imágenes Docker")
    for nombre in FUENTES:
        if nombre == "ejecucion" or (nombre == "frio" and not args.con_frio):
            continue
        resultados[nombre] = correr_fuente(nombre)
        r = resultados[nombre]
        print(f"{'PASA' if r.cumplidas == r.total else 'FALLA'} {nombre} -> {r.cumplidas}/{r.total}: {r.detalle}", flush=True)
    if args.con_docker:
        resultados.update(fuentes_docker())
        for nombre in ("stack", "ejecucion"):
            if nombre in resultados:
                r = resultados[nombre]
                print(f"{'PASA' if r.cumplidas == r.total else 'FALLA'} {nombre} -> {r.cumplidas}/{r.total}: {r.detalle}")
            else:
                pendientes.append(nombre)
    filas = puntuar(resultados)
    puntaje = sum(fila[3] for fila in filas)
    estados = estados_no_compensables(resultados)
    veredicto = decidir(puntaje, estados, pendientes)
    for identificador, nombre, peso, puntos, _ in filas:
        print(f"{identificador} {nombre}: {puntos:.1f}/{peso}")
    for identificador, estado in estados.items():
        print(f"{identificador}: {estado}")
    print(f"Puntaje orientativo: {puntaje:.1f}/100; nota estimada {nota(puntaje):.1f}")
    print(f"Resultado: {veredicto[0]} — {veredicto[1]}")
    if args.escribir:
        INFORME.write_text(generar_informe(resultados, filas, estados, veredicto, pendientes), encoding="utf-8")
        print(f"Informe escrito: {INFORME.relative_to(RAIZ)}")
    return {"APRUEBA": 0, "NO APRUEBA": 1, "PROVISIONAL": 2}[veredicto[0]]


if __name__ == "__main__":
    raise SystemExit(main())
