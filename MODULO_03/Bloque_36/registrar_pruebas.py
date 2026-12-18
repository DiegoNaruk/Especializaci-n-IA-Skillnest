import json
import sys
from datetime import date
from pathlib import Path

import httpx2

from MODULO_03.Bloque_36.casos import CASOS, ejecutar_caso


RUTA = Path(__file__).resolve().parents[2] / "docs" / "registro_pruebas.md"


def verificar_cobertura(casos):
    errores = []
    validos = [caso for caso in casos if caso["id"].startswith("V-")]
    invalidos = [caso for caso in casos if caso["id"].startswith("I-")]
    if len(validos) < 3:
        errores.append(f"hay {len(validos)} casos válidos y se piden 3")
    if len(invalidos) < 5:
        errores.append(f"hay {len(invalidos)} casos inválidos y se piden 5")
    for estado in (404, 405, 422):
        if not any(caso["estado"] == estado for caso in invalidos):
            errores.append(f"ningún caso inválido espera el estado {estado}")
    return errores


def describir(caso):
    cuerpo = caso.get("contenido")
    if cuerpo is None and "json" in caso:
        cuerpo = json.dumps(caso["json"], ensure_ascii=False)
    peticion = f"{caso['metodo']} {caso['ruta']}"
    if cuerpo:
        peticion += f" {cuerpo[:40]}{'...' if len(cuerpo) > 40 else ''}"
    return peticion.replace("|", "/").replace("\n", " ")


def registrar(base_url):
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        filas = [(caso, *ejecutar_caso(cliente, caso)[:2]) for caso in CASOS]
    cumplidos = sum(ok for _, ok, _ in filas)
    lineas = [
        "# Registro de pruebas de la API",
        f"Fecha: {date.today()}",
        f"Servicio probado: {base_url} (cliente: httpx2)",
        f"Resultado: {cumplidos} de {len(filas)} casos cumplidos",
        "",
        "| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |",
        "|---|---|---|---|---|---|",
    ]
    for caso, ok, estado in filas:
        resultado = "PASA" if ok else "FALLA"
        lineas.append(
            f"| {caso['id']} | {caso['descripcion']} | {describir(caso)} "
            f"| {caso['estado']} | {estado} | {resultado} |"
        )
    RUTA.parent.mkdir(parents=True, exist_ok=True)
    RUTA.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return cumplidos, len(filas)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    errores = verificar_cobertura(CASOS)
    for error in errores:
        print(f"ERROR: {error}")
    if errores:
        sys.exit(1)
    try:
        cumplidos, total = registrar(base)
    except httpx2.RequestError as error:
        sys.exit(f"No se pudo completar la conexión con {base}: {error}")
    print(f"Registro escrito en {RUTA}: {cumplidos} de {total} casos")
    sys.exit(0 if cumplidos == total else 1)
