"""Ejecuta y respalda la demostración local de Friendly Flete."""

import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import NamedTuple

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from MODULO_03.Gate_3.medir_guion import PALABRAS_POR_MINUTO

RESPALDO = Path(__file__).resolve().parent / "docs" / "demo_respaldo.md"
SEGUNDOS_POR_PASO = 8
LIMITE_DEMO = 120
LIMITE_RESPUESTA = 2.0
PREGUNTA = "Cotiza un flete de carga liviana desde Talagante a San Bernardo"
VALOR = "¿Cuál es el valor de un flete de carga liviana desde Talagante a San Bernardo?"


class Paso(NamedTuple):
    id: str
    titulo: str
    dices: str
    destino: str
    metodo: str
    ruta: str
    cuerpo: dict[str, str] | None
    estado: int
    contiene: tuple[str, ...]


PASOS = (
    Paso("PASO-1", "Servicio vivo", "El servicio responde y usa el motor simulado.",
         "simulado", "GET", "/salud", None, 200, ('"estado":"ok"', '"modelo_activo":"simulado"')),
    Paso("PASO-2", "Cotización y fuente", "Cotizo el tramo y muestro la tarifa y su fuente simulada.",
         "simulado", "POST", "/consulta", {"consulta": PREGUNTA}, 200, ("28000", "tarifario_fletes_ligeros")),
    Paso("PASO-3", "Envío simulado", "Consulto un envío ficticio y muestro su estado.",
         "simulado", "GET", "/envios/FF-001", None, 200, ('"pedido_id":"FF-001"', '"estado":"pendiente"')),
    Paso("PASO-4", "Envío inexistente", "Una orden inexistente produce un error controlado.",
         "simulado", "GET", "/envios/FF-999", None, 404, ("no_encontrado",)),
    Paso("PASO-5", "Mitigaciones experimentales", "Este ensayo separado rechaza un caso, pero A-07 evade el filtro; no protege la API.",
         "experimental", "COMANDO", "MODULO_03.Bloque_43.verificar_mitigaciones", None, 0,
         ("PASA   A-01", "LIMITE A-07", "0 fallan")),
    Paso("PASO-6", "Limitación de sinónimos", "La palabra valor no activa la tarifa; es una limitación conocida.",
         "simulado", "POST", "/consulta", {"consulta": VALOR}, 200, ("No encuentro", '"tarifa_desglosada":null')),
    Paso("PASO-7", "Motor no disponible", "Sin motor real ni respaldo, salud devuelve 503 en lugar de cambiarlo sin permiso.",
         "real", "GET", "/salud", None, 503, ('"modelo_activo":"ninguno"',)),
)


class Resultado(NamedTuple):
    paso: Paso
    estado: int | None
    salida: str
    segundos: float
    ok: bool
    detalle: str


def puerto_libre() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def pedir(puerto: int, paso: Paso) -> tuple[int, str]:
    datos = json.dumps(paso.cuerpo).encode() if paso.cuerpo is not None else None
    pedido = urllib.request.Request(
        f"http://127.0.0.1:{puerto}{paso.ruta}", data=datos, method=paso.metodo,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(pedido, timeout=5) as respuesta:
            return respuesta.status, respuesta.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode("utf-8")


def arrancar(modo: str) -> tuple[subprocess.Popen, int]:
    puerto = puerto_libre()
    entorno = os.environ.copy()
    entorno.update({
        "MODELO": modo, "PERMITIR_RESPALDO": "0", "GEMINI_API_KEY": "",
        "ENTORNO": "desarrollo", "PYTHONDONTWRITEBYTECODE": "1",
    })
    proceso = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "MODULO_03.Bloque_38.servicio.main:app",
         "--host", "127.0.0.1", "--port", str(puerto), "--log-level", "error"],
        cwd=RAIZ, env=entorno, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
    )
    limite = time.monotonic() + 15
    while time.monotonic() < limite:
        if proceso.poll() is not None:
            _, error = proceso.communicate()
            raise RuntimeError(f"la API {modo} terminó al iniciar: {error.strip()}")
        try:
            estado, texto = pedir(puerto, PASOS[0] if modo == "simulado" else PASOS[-1])
            esperado = 200 if modo == "simulado" else 503
            if estado == esperado and json.loads(texto).get("modelo_activo") == ("simulado" if modo == "simulado" else "ninguno"):
                return proceso, puerto
        except (OSError, ValueError):
            time.sleep(0.1)
    detener(proceso)
    raise RuntimeError(f"la API {modo} no respondió correctamente en el puerto {puerto}")


def detener(proceso: subprocess.Popen) -> None:
    if proceso.poll() is None:
        proceso.terminate()
        try:
            proceso.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proceso.kill()
            proceso.wait(timeout=5)
    proceso.communicate()


def evaluar(paso: Paso, estado: int, salida: str, segundos: float) -> tuple[bool, str]:
    if estado != paso.estado:
        return False, f"estado {estado}; se esperaba {paso.estado}"
    faltan = [texto for texto in paso.contiene if texto not in salida]
    if faltan:
        return False, f"falta el resultado esperado: {faltan[0]}"
    if segundos > LIMITE_RESPUESTA:
        return False, f"tardó {segundos:.2f} s; el máximo es {LIMITE_RESPUESTA:.1f} s"
    return True, f"estado {estado}, {segundos:.2f} s"


def tiempo(habla: float, servicio: float) -> tuple[bool, str]:
    manos = len(PASOS) * SEGUNDOS_POR_PASO
    total = habla + manos + servicio
    return total <= LIMITE_DEMO, (
        f"{total:.1f} s estimados: {habla:.1f} hablando, {manos} de interacción "
        f"y {servicio:.2f} de ejecución; límite {LIMITE_DEMO} s"
    )


def ensayar(puertos: dict[str, int]) -> list[Resultado]:
    resultados = []
    for paso in PASOS:
        inicio = time.perf_counter()
        try:
            if paso.destino == "experimental":
                ejecucion = subprocess.run(
                    [sys.executable, "-m", paso.ruta], cwd=RAIZ, capture_output=True,
                    text=True, timeout=10,
                )
                estado, salida = ejecucion.returncode, ejecucion.stdout + ejecucion.stderr
            else:
                estado, salida = pedir(puertos[paso.destino], paso)
            segundos = time.perf_counter() - inicio
            ok, detalle = evaluar(paso, estado, salida, segundos)
            resultados.append(Resultado(paso, estado, salida.strip(), segundos, ok, detalle))
        except (OSError, UnicodeError, subprocess.SubprocessError, KeyError) as error:
            resultados.append(Resultado(paso, None, "", time.perf_counter() - inicio, False, str(error)))
    return resultados


def documento(resultados: list[Resultado]) -> str:
    if tuple(r.paso for r in resultados) != PASOS or any(not r.ok for r in resultados):
        raise ValueError("no se genera respaldo con pasos incompletos o fallidos")
    registros = [(r.paso.id, r.estado, r.salida) for r in resultados]
    huella = hashlib.sha256(json.dumps(registros, ensure_ascii=True).encode()).hexdigest()[:12]
    lineas = [
        "# Respaldo de la demo", "",
        "Respuestas reales de un ensayo automático local con datos ficticios. "
        "No es una grabación ni demuestra una presentación en vivo.", "",
        f"Huella de respuestas: {huella}", "",
    ]
    for resultado in resultados:
        paso = resultado.paso
        peticion = f"{paso.metodo} {paso.ruta}"
        if paso.cuerpo:
            peticion += " " + json.dumps(paso.cuerpo, ensure_ascii=False)
        lineas.extend([
            f"## {paso.id} {paso.titulo}", "", f"Qué decir: {paso.dices}", "",
            f"Petición: `{peticion}`", "", f"Resultado ({resultado.estado}):", "",
            "```text", resultado.salida, "```", "",
        ])
    return "\n".join(lineas)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modos = parser.add_mutually_exclusive_group()
    modos.add_argument("--respaldo", action="store_true", help="Guarda el respaldo del ensayo exitoso.")
    modos.add_argument("--comprobar", action="store_true", help="Comprueba que el respaldo siga vigente.")
    args = parser.parse_args()
    procesos = []
    try:
        puertos = {}
        for modo in ("simulado", "real"):
            proceso, puerto = arrancar(modo)
            procesos.append(proceso)
            puertos[modo] = puerto
        resultados = ensayar(puertos)
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"FALLA inicio de la demo: {error}")
        return 1
    finally:
        for proceso in reversed(procesos):
            detener(proceso)
    for resultado in resultados:
        print(f"{'PASA' if resultado.ok else 'FALLA'} {resultado.paso.id} {resultado.paso.titulo} -> {resultado.detalle}")
    habla = sum(len(p.dices.split()) for p in PASOS) * 60 / PALABRAS_POR_MINUTO
    ok_tiempo, detalle = tiempo(habla, sum(r.segundos for r in resultados))
    print(f"{'PASA' if ok_tiempo else 'FALLA'} TIEMPO -> {detalle}")
    cumplidas = sum(r.ok for r in resultados) + ok_tiempo
    print(f"\n{cumplidas} de {len(PASOS) + 1} comprobaciones cumplidas")
    if cumplidas != len(PASOS) + 1:
        return 1
    generado = documento(resultados)
    if args.respaldo:
        RESPALDO.write_text(generado, encoding="utf-8")
        print(f"Respaldo escrito: {RESPALDO.relative_to(RAIZ)}")
    elif args.comprobar:
        try:
            vigente = RESPALDO.read_text(encoding="utf-8") == generado
        except (OSError, UnicodeError) as error:
            print(f"FALLA respaldo: {error}")
            return 1
        if not vigente:
            print("FALLA respaldo: no coincide con el ensayo actual")
            return 1
        print("Respaldo vigente")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
