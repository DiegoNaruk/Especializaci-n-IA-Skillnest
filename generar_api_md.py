"""Genera o comprueba la referencia de la API con ejemplos en memoria."""

import argparse
import base64
import contextlib
import json
import os
import re
import shlex
import sys
from pathlib import Path
from typing import Any
from unittest.mock import patch

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, Ejemplo
from MODULO_03.Bloque_38.servicio import logica
from MODULO_03.Bloque_38.servicio.main import app


SALIDA = Path(__file__).resolve().parent / "docs" / "api.md"
BASE = "http://127.0.0.1:18000"
METODOS_HTTP = {"get", "post", "put", "patch", "delete", "head", "options", "trace"}


def operaciones(spec: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    return {
        (metodo.upper(), ruta): operacion
        for ruta, metodos in spec["paths"].items()
        for metodo, operacion in metodos.items()
        if metodo.lower() in METODOS_HTTP
    }


def coincide(ruta: str, plantilla: str) -> bool:
    partes = re.split(r"(\{[^{}]+\})", plantilla)
    expresion = "".join("[^/]+" if p.startswith("{") and p.endswith("}") else re.escape(p) for p in partes)
    return re.fullmatch(expresion, ruta) is not None


def agrupar(spec: dict[str, Any], ejemplos: list[Ejemplo]) -> dict[tuple[str, str], list[Ejemplo]]:
    disponibles = operaciones(spec)
    grupos: dict[tuple[str, str], list[Ejemplo]] = {}
    ids: set[str] = set()
    for ejemplo in ejemplos:
        identificador = ejemplo["id"]
        if identificador in ids:
            raise ValueError(f"identificador repetido: {identificador}")
        ids.add(identificador)
        ruta, metodo = ejemplo["ruta"], ejemplo["metodo"]
        if not ruta.startswith("/") or ruta.startswith("//"):
            raise ValueError(f"{identificador}: se requiere una ruta local absoluta")
        candidatos = [clave for clave in disponibles if clave[0] == metodo and coincide(ruta, clave[1])]
        if len(candidatos) != 1:
            raise ValueError(f"{identificador}: {metodo} {ruta} no identifica una operación única")
        clave = candidatos[0]
        if str(ejemplo["estado_esperado"]) not in disponibles[clave]["responses"]:
            raise ValueError(f"{identificador}: el estado esperado no está declarado en el contrato")
        grupos.setdefault(clave, []).append(ejemplo)
    return grupos


def sin_ejemplos(spec: dict[str, Any], ejemplos: list[Ejemplo] | None = None) -> list[str]:
    grupos = agrupar(spec, EJEMPLOS if ejemplos is None else ejemplos)
    return [f"{metodo} {ruta}" for metodo, ruta in operaciones(spec) if (metodo, ruta) not in grupos]


def tipo(esquema: dict[str, Any]) -> str:
    if "$ref" in esquema:
        return esquema["$ref"].rsplit("/", 1)[-1]
    if "anyOf" in esquema:
        return " o ".join(tipo(opcion) for opcion in esquema["anyOf"])
    if esquema.get("type") == "array":
        return f"lista de {tipo(esquema.get('items', {}))}"
    return esquema.get("type", "objeto")


def regla(esquema: dict[str, Any]) -> str:
    partes = []
    if "minLength" in esquema:
        partes.append(f"mínimo {esquema['minLength']} caracteres")
    if "maxLength" in esquema:
        partes.append(f"máximo {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    if "enum" in esquema:
        partes.append("valores: " + ", ".join(str(valor) for valor in esquema["enum"]))
    for opcion in esquema.get("anyOf", []):
        detalle = regla(opcion)
        if detalle != "sin restricción adicional declarada":
            partes.append(detalle)
    return "; ".join(partes) or "sin restricción adicional declarada"


def celda(valor: object) -> str:
    return str(valor).replace("|", r"\|").replace("\n", " ")


def curl(ejemplo: Ejemplo) -> str:
    comando = ["curl", "--silent", "--show-error", "--include"]
    if ejemplo["metodo"] != "GET" or "json" in ejemplo:
        comando += ["-X", ejemplo["metodo"]]
    if "json" in ejemplo:
        comando += ["-H", "Content-Type: application/json", "--data", json.dumps(ejemplo["json"], ensure_ascii=False)]
    comando.append(BASE + ejemplo["ruta"])
    return shlex.join(comando)


def powershell(ejemplo: Ejemplo) -> str:
    url = base64.b64encode((BASE + ejemplo["ruta"]).encode()).decode("ascii")
    codigo = (
        "import base64, json, httpx2; "
        f"url = base64.b64decode('{url}').decode('utf-8'); "
    )
    if "json" in ejemplo:
        cuerpo = base64.b64encode(json.dumps(ejemplo["json"], ensure_ascii=False).encode()).decode("ascii")
        codigo += f"datos = json.loads(base64.b64decode('{cuerpo}')); "
        codigo += f"r = httpx2.request('{ejemplo['metodo']}', url, json=datos); "
    else:
        codigo += f"r = httpx2.request('{ejemplo['metodo']}', url); "
    codigo += "print(r.status_code, r.json())"
    return f'.venv\\Scripts\\python.exe -c "{codigo}"'


def ejecutar(cliente: TestClient, ejemplo: Ejemplo) -> tuple[int, Any]:
    escenario = ejemplo.get("escenario")
    entorno = {
        "MODELO": "real" if escenario == "modelo_no_disponible" else "simulado",
        "PERMITIR_RESPALDO": "0", "GEMINI_API_KEY": "", "ENTORNO": "desarrollo",
    }
    fallo = (
        patch.object(logica, "responder", side_effect=RuntimeError("fallo sintético"))
        if escenario == "fallo_inyectado" else contextlib.nullcontext()
    )
    with patch.dict(os.environ, entorno), fallo:
        respuesta = cliente.request(ejemplo["metodo"], ejemplo["ruta"], json=ejemplo.get("json"))
    if respuesta.status_code != ejemplo["estado_esperado"]:
        raise ValueError(
            f"{ejemplo['id']}: HTTP {respuesta.status_code}; se esperaba {ejemplo['estado_esperado']}"
        )
    try:
        cuerpo = respuesta.json()
    except ValueError as error:
        raise ValueError(f"{ejemplo['id']}: la respuesta no es JSON válido") from error
    return respuesta.status_code, cuerpo


def seccion_ejemplo(cliente: TestClient, ejemplo: Ejemplo) -> list[str]:
    estado, cuerpo = ejecutar(cliente, ejemplo)
    lineas = [f"### {ejemplo['id']}. {ejemplo['titulo']}", ""]
    if ejemplo.get("escenario") == "modelo_no_disponible":
        lineas.extend([
            "Caso controlado: inicia la API con `MODELO` en `real`, `PERMITIR_RESPALDO` en `0` "
            "y `GEMINI_API_KEY` vacía; con otra configuración el comando puede responder distinto.", "",
        ])
    elif ejemplo.get("escenario") == "fallo_inyectado":
        lineas.extend([
            "Caso controlado: el generador inyecta una excepción en la lógica para mostrar el error 500. "
            "El comando por sí solo no provoca esa excepción.", "",
        ])
    lineas.extend([
        "```bash", curl(ejemplo), "```", "",
        "En Windows PowerShell, desde la raíz y con las dependencias de desarrollo instaladas:",
        "", "```powershell", powershell(ejemplo), "```", "",
        f"Respuesta observada: HTTP **{estado}**.", "",
        "```json", json.dumps(cuerpo, ensure_ascii=False, indent=2, sort_keys=True), "```", "",
    ])
    return lineas


def seccion_operacion(
    cliente: TestClient, metodo: str, ruta: str, operacion: dict[str, Any], ejemplos: list[Ejemplo],
    spec: dict[str, Any],
) -> list[str]:
    lineas = [f"## {metodo} {ruta}", "", operacion.get("summary", "Operación sin descripción"), ""]
    if operacion.get("description"):
        lineas.extend([operacion["description"], ""])
    parametros = operacion.get("parameters", [])
    if parametros:
        lineas.extend(["**Parámetros**", "", "| Nombre | Ubicación | Obligatorio | Tipo y reglas | Descripción |",
                       "|---|---|---|---|---|"])
        for parametro in parametros:
            esquema = parametro.get("schema", {})
            valores = [
                f"`{parametro['name']}`", parametro.get("in", "-"), "sí" if parametro.get("required") else "no",
                f"{tipo(esquema)}; {regla(esquema)}", parametro.get("description", esquema.get("description", "-")),
            ]
            lineas.append("| " + " | ".join(celda(valor) for valor in valores) + " |")
        lineas.append("")
    cuerpo = operacion.get("requestBody")
    if cuerpo:
        esquema = cuerpo["content"]["application/json"]["schema"]
        lineas.extend([
            f"**Cuerpo JSON:** esquema `{tipo(esquema)}`; {'obligatorio' if cuerpo.get('required') else 'opcional'}.",
            "Los campos y restricciones están en la sección de esquemas.", "",
        ])
    lineas.extend(["**Estados declarados en OpenAPI**", "", "| Estado | Descripción | Esquema JSON |", "|---|---|---|"])
    for codigo, respuesta in operacion["responses"].items():
        esquema = respuesta.get("content", {}).get("application/json", {}).get("schema")
        nombre = tipo(esquema) if esquema else "no declarado"
        lineas.append(f"| {celda(codigo)} | {celda(respuesta.get('description', '-'))} | {celda(nombre)} |")
    lineas.extend(["", "Los estados declarados no implican que cada caso se haya reproducido.", ""])
    if ruta == "/salud":
        propiedades = spec["components"]["schemas"]["Salud"]["properties"]
        lineas.extend(["**Campos de la respuesta**", "", "| Campo | Significado |", "|---|---|"])
        for campo, definicion in propiedades.items():
            lineas.append(f"| `{celda(campo)}` | {celda(definicion.get('description', '-'))} |")
        lineas.extend([
            "", "En el 503, `modelo_activo` es `ninguno` y `motivo` explica por qué no hay motor.", "",
        ])
    elif ruta == "/envios/{pedido_id}":
        lineas.extend(["**Pedidos que existen (datos simulados)**", "", "| Pedido | Estado |", "|---|---|"])
        for pedido, estado in sorted(logica.PEDIDOS.items()):
            lineas.append(f"| `{celda(pedido)}` | {celda(estado)} |")
        lineas.extend([
            "", "Un identificador válido no listado devuelve 404; uno mal formado devuelve 422.", "",
        ])
    for ejemplo in ejemplos:
        lineas.extend(seccion_ejemplo(cliente, ejemplo))
    return lineas


def seccion_esquemas(spec: dict[str, Any]) -> list[str]:
    lineas = ["## Esquemas del contrato", ""]
    for nombre, esquema in sorted(spec["components"]["schemas"].items()):
        requeridos = set(esquema.get("required", []))
        lineas.extend([
            f"### {nombre}", "", "| Campo | Tipo | Obligatorio | Regla | Descripción |",
            "|---|---|---|---|---|",
        ])
        for campo, definicion in esquema.get("properties", {}).items():
            valores = [
                f"`{campo}`", tipo(definicion), "sí" if campo in requeridos else "no",
                regla(definicion), definicion.get("description", "-"),
            ]
            lineas.append("| " + " | ".join(celda(valor) for valor in valores) + " |")
        lineas.append("")
    return lineas


def documento(spec: dict[str, Any] | None = None, ejemplos: list[Ejemplo] | None = None) -> str:
    spec = app.openapi() if spec is None else spec
    ejemplos = EJEMPLOS if ejemplos is None else ejemplos
    grupos = agrupar(spec, ejemplos)
    faltan = [f"{metodo} {ruta}" for metodo, ruta in operaciones(spec) if (metodo, ruta) not in grupos]
    if faltan:
        raise ValueError("sin ejemplos: " + ", ".join(faltan))
    lineas = [
        "# Referencia de la API Friendly Flete", "",
        "Generada con `generar_api_md.py` a partir de OpenAPI y de peticiones ejecutadas en memoria; no editar a mano.",
        "Los datos y el motor de los ejemplos son simulados. No se usó una clave ni un servicio externo.",
        f"Dirección base para la API local: {BASE}.", "",
        "OpenAPI declara los estados de cada operación. Los ejemplos muestran únicamente los casos ejecutados.",
        "Los errores 404, 422, 500 y el 503 de consulta usan el esquema `ErrorRespuesta`. "
        "El 503 de `/salud` tiene otro cuerpo y su esquema no está declarado en OpenAPI.", "",
    ]
    with TestClient(app, raise_server_exceptions=False) as cliente:
        for (metodo, ruta), operacion in operaciones(spec).items():
            lineas.extend(seccion_operacion(cliente, metodo, ruta, operacion, grupos[(metodo, ruta)], spec))
    lineas.extend(seccion_esquemas(spec))
    return "\n".join(lineas).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comprobar", action="store_true", help="Comprueba el documento sin modificarlo.")
    argumentos = parser.parse_args(argv)
    print("Nota: el ejemplo E-07 provoca un error 500 simulado y puede generar un registro de error.", flush=True)
    try:
        texto = documento()
        if argumentos.comprobar:
            actual = SALIDA.read_text(encoding="utf-8")
            if actual != texto:
                print(f"{SALIDA} está desactualizado; ejecuta python generar_api_md.py", file=sys.stderr)
                return 1
            print(f"{SALIDA} está al día con el servicio")
        else:
            SALIDA.parent.mkdir(parents=True, exist_ok=True)
            SALIDA.write_text(texto, encoding="utf-8")
            print(f"Escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    except (OSError, UnicodeError, ValueError, KeyError) as error:
        print(f"No se pudo generar la referencia: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
