import json
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import httpx2

from casos import CASOS, ejecutar_caso


DIRECTORIO = Path(__file__).resolve().parent
PROYECTO = f"friendly-flete-prueba-{uuid4().hex[:12]}"
API = "http://127.0.0.1:18000"
INTERFAZ = "http://127.0.0.1:18080"
PREGUNTA = "Cotiza un flete de carga liviana desde Talagante a San Bernardo"


def compose(*args):
    return subprocess.run(
        ["docker", "compose", "-p", PROYECTO, *args],
        cwd=DIRECTORIO,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def configuracion_valida():
    compose("config", "--quiet")
    return True, "compose.yaml valido"


def arranca():
    compose("up", "-d", "--build", "--wait", "--wait-timeout", "120")
    return True, "los servicios arrancaron"


def servicios_sanos():
    texto = compose("ps", "--format", "json")
    if texto.startswith("["):
        filas = json.loads(texto)
    else:
        filas = [json.loads(linea) for linea in texto.splitlines() if linea.strip()]
    estados = {fila["Service"]: fila.get("Health") or fila.get("State") for fila in filas}
    ok = estados == {"api": "healthy", "interfaz": "healthy"}
    return ok, f"servicios: {estados}"


def api_responde():
    respuesta = httpx2.get(API + "/salud", timeout=5, trust_env=False)
    datos = respuesta.json()
    ok = respuesta.status_code == 200 and isinstance(datos, dict) and datos.get("estado") == "ok"
    return ok, f"GET /salud -> HTTP {respuesta.status_code}"


def interfaz_llega_a_api():
    respuesta = httpx2.get(
        INTERFAZ + "/preguntar", params={"texto": PREGUNTA}, timeout=10, trust_env=False
    )
    datos = respuesta.json()
    ok = (
        respuesta.status_code == 200
        and isinstance(datos, dict)
        and isinstance(datos.get("respuesta"), str)
        and isinstance(datos.get("fuentes"), list)
        and "28000" in datos.get("respuesta", "")
        and "tarifario_fletes_ligeros" in datos.get("fuentes", [])
    )
    return ok, f"interfaz -> API, HTTP {respuesta.status_code}"


def casos_pasan():
    with httpx2.Client(base_url=API, timeout=10, trust_env=False) as cliente:
        resultados = [(caso["id"], ejecutar_caso(cliente, caso)) for caso in CASOS]
    fallidos = [identificador for identificador, (ok, _, _) in resultados if not ok]
    evidencia = f"{len(CASOS) - len(fallidos)} de {len(CASOS)} casos"
    if fallidos:
        evidencia += f"; fallan: {', '.join(fallidos)}"
    return not fallidos, evidencia


def baja_limpia():
    compose("down", "--remove-orphans")
    restantes = compose("ps", "--all", "-q")
    return not restantes, "sin contenedores del proyecto" if not restantes else "quedan contenedores del proyecto"


COMPROBACIONES = [
    ("STK-1", "compose.yaml valido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "todos los servicios sanos", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz llega a la API", interfaz_llega_a_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]


def ejecutar():
    cumplidas = 0
    requiere_limpieza = False
    limpieza_ok = True
    try:
        for identificador, descripcion, prueba in COMPROBACIONES:
            if identificador == "STK-2":
                requiere_limpieza = True
            try:
                ok, evidencia = prueba()
            except subprocess.CalledProcessError as error:
                ok, evidencia = False, (error.stderr or error.stdout or "fallo Docker").strip()[-500:]
            except (OSError, httpx2.HTTPError, ValueError, KeyError) as error:
                ok, evidencia = False, f"{type(error).__name__}: {error}"
            print(f'{"PASA " if ok else "FALLA"} {identificador} {descripcion} -> {evidencia}')
            cumplidas += ok
            if identificador == "STK-7" and ok:
                requiere_limpieza = False
            if identificador in ("STK-1", "STK-2") and not ok:
                break
    finally:
        if requiere_limpieza:
            try:
                compose("down", "--remove-orphans")
            except (OSError, subprocess.CalledProcessError) as error:
                print(f"FALLA limpieza del proyecto {PROYECTO}: {error}", file=sys.stderr)
                limpieza_ok = False
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES) and limpieza_ok


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
