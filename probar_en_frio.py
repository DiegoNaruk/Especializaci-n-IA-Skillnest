"""Sigue los comandos del README recibido en un clon limpio de Git."""

import argparse
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from verificar_readme import RAIZ, comandos_de, validar_comandos


def ejecutar(comando: list[str], carpeta: Path, entorno: dict[str, str], timeout: int = 180) -> tuple[bool, str]:
    try:
        resultado = subprocess.run(
            comando, cwd=carpeta, env=entorno, capture_output=True, text=True, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return False, str(error)
    lineas = (resultado.stdout + resultado.stderr).strip().splitlines()
    return resultado.returncode == 0, f"código {resultado.returncode}: {lineas[-1] if lineas else 'sin salida'}"


def consulta_documentada(texto: str, puerto: int) -> list[str]:
    comandos = comandos_de(texto, "cómo comprobar")
    if len(comandos) != 2:
        raise ValueError("la comprobación debe contener una consulta de salud y otra de cotización")
    prefijo = ["curl", "--fail", "--silent", "--show-error"]
    if comandos[0] != [*prefijo, f"http://127.0.0.1:{puerto}/salud"]:
        raise ValueError("comando de salud no permitido")
    consulta = comandos[1]
    if (
        len(consulta) != 11 or consulta[:9] != [
            *prefijo, "-X", "POST", "-H", "Content-Type: application/json", "--data",
        ] or consulta[10] != f"http://127.0.0.1:{puerto}/consulta"
    ):
        raise ValueError("comando de consulta no permitido")
    cuerpo = json.loads(consulta[9])
    if not isinstance(cuerpo, dict) or set(cuerpo) != {"consulta"} or not isinstance(cuerpo["consulta"], str):
        raise ValueError("la consulta debe ser un objeto JSON con el campo consulta")
    return consulta


def puerto_disponible(puerto: int) -> bool:
    with socket.socket() as conexion:
        conexion.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            conexion.bind(("127.0.0.1", puerto))
        except OSError:
            return False
    return True


def esperar_salud(proceso: subprocess.Popen, puerto: int) -> tuple[bool, str]:
    limite = time.monotonic() + 20
    while time.monotonic() < limite:
        if proceso.poll() is not None:
            return False, f"uvicorn terminó con código {proceso.returncode}"
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{puerto}/salud", timeout=1) as respuesta:
                salud = json.load(respuesta)
            if isinstance(salud, dict) and salud.get("estado") == "ok" and salud.get("modelo_activo") == "simulado":
                return True, "salud correcta con motor simulado"
            return False, "la salud no confirmó el motor simulado"
        except (OSError, ValueError):
            time.sleep(0.25)
    return False, "la API no respondió en 20 segundos"


def detener(proceso: subprocess.Popen) -> None:
    if proceso.poll() is None:
        proceso.terminate()
        try:
            proceso.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proceso.kill()
            proceso.wait(timeout=10)


def recorrido(repo: Path = RAIZ) -> list[tuple[str, bool, str]]:
    resultados: list[tuple[str, bool, str]] = []
    entorno = os.environ.copy()
    entorno.pop("PYTHONPATH", None)
    entorno.pop("VIRTUAL_ENV", None)
    entorno.update({
        "PYTHONDONTWRITEBYTECODE": "1", "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "MODELO": "simulado", "ENTORNO": "desarrollo", "PERMITIR_RESPALDO": "0", "GEMINI_API_KEY": "",
    })
    with tempfile.TemporaryDirectory(prefix="friendly-flete-frio-") as temporal:
        clon = Path(temporal) / "proyecto"
        ok, detalle = ejecutar(["git", "clone", "--quiet", "--no-hardlinks", "--", str(repo.resolve()), str(clon)], repo, entorno)
        resultados.append(("FRIO-1 clon limpio", ok, detalle))
        if not ok:
            return resultados
        try:
            texto = (clon / "README.md").read_text(encoding="utf-8")
            instalacion, pruebas, servidor = validar_comandos(texto, clon)
            puerto = int(servidor[-1])
            consulta = consulta_documentada(texto, puerto)
        except (OSError, UnicodeError, ValueError) as error:
            resultados.append(("FRIO-2 instalación", False, str(error)))
            return resultados
        for comando in instalacion:
            ok, detalle = ejecutar(comando, clon, entorno)
            if not ok:
                resultados.append(("FRIO-2 instalación", False, detalle))
                return resultados
        resultados.append(("FRIO-2 instalación", True, f"{len(instalacion)} comandos del README completados"))
        ok, detalle = ejecutar(pruebas, clon, entorno)
        resultados.append(("FRIO-3 pruebas", ok, detalle))
        if not ok:
            return resultados
        if not puerto_disponible(puerto):
            resultados.append(("FRIO-4 arranque", False, f"el puerto {puerto} está ocupado"))
            return resultados
        try:
            proceso = subprocess.Popen(servidor, cwd=clon, env=entorno, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as error:
            resultados.append(("FRIO-4 arranque", False, str(error)))
            return resultados
        try:
            ok, detalle = esperar_salud(proceso, puerto)
            resultados.append(("FRIO-4 arranque", ok, detalle))
            if not ok:
                return resultados
            try:
                respuesta = subprocess.run(consulta, cwd=clon, env=entorno, capture_output=True, text=True, timeout=10)
                if respuesta.returncode:
                    resultados.append(("FRIO-5 consulta", False, f"curl terminó con código {respuesta.returncode}: {respuesta.stderr.strip()}"))
                    return resultados
                cuerpo = json.loads(respuesta.stdout)
                tarifa = cuerpo.get("tarifa_desglosada") if isinstance(cuerpo, dict) else None
                ok = (
                    isinstance(cuerpo, dict) and cuerpo.get("fuentes") == ["tarifario_fletes_ligeros"]
                    and isinstance(tarifa, dict) and tarifa.get("total_clp") == 28000
                )
                resultados.append(("FRIO-5 consulta", ok, "tarifa y fuente esperadas" if ok else "la respuesta no coincide con el README"))
            except (OSError, subprocess.TimeoutExpired, ValueError) as error:
                resultados.append(("FRIO-5 consulta", False, str(error)))
        finally:
            detener(proceso)
    return resultados


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=RAIZ, help="Repositorio local cuyos commits se clonan.")
    argumentos = parser.parse_args(argv)
    if not argumentos.repo.is_dir():
        print(f"No existe el repositorio: {argumentos.repo}", file=sys.stderr)
        return 2
    resultados = recorrido(argumentos.repo)
    for nombre, ok, detalle in resultados:
        print(f"{'PASA' if ok else 'FALLA':5} {nombre} -> {detalle}")
    cumplidos = sum(ok for _, ok, _ in resultados)
    print(f"\n{cumplidos} de 5 pasos cumplidos")
    return 0 if len(resultados) == 5 and cumplidos == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
