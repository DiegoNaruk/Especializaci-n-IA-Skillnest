"""Comprueba un defecto en una copia aislada de los bloques 38 y 39."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
FUENTES = (Path("MODULO_03/Bloque_38/servicio"), Path("MODULO_03/Bloque_39"))
PRUEBAS = Path("MODULO_03/Bloque_39/Tests/parciales")
IGNORAR = shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc")


def ejecutar_pytest(raiz: Path, prueba: Path) -> subprocess.CompletedProcess[str]:
    entorno = os.environ.copy()
    entorno.update(
        PYTHONPATH=str(raiz),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    return subprocess.run(
        [sys.executable, "-m", "pytest", str(prueba), "-q", "--tb=no", "-p", "no:cacheprovider"],
        cwd=raiz,
        env=entorno,
        capture_output=True,
        text=True,
        timeout=60,
    )


def main(archivo: str, viejo: str, nuevo: str, prueba: str) -> int:
    origen = (RAIZ / archivo).resolve()
    test = (RAIZ / prueba).resolve()
    if not any(origen.is_relative_to(RAIZ / fuente) for fuente in FUENTES):
        print("ERROR: el archivo debe pertenecer a la cadena o al servicio del Bloque 38.")
        return 2
    if not test.is_relative_to(RAIZ / PRUEBAS) or not origen.is_file() or not test.is_file():
        print("ERROR: no existe el archivo o la prueba parcial indicada.")
        return 2
    texto = origen.read_text(encoding="utf-8")
    veces = texto.count(viejo) if viejo else 0
    if veces != 1:
        print(f"ERROR: el texto aparece {veces} veces; debe aparecer exactamente una vez.")
        return 2
    if viejo == nuevo:
        print("ERROR: el defecto debe modificar el texto original.")
        return 2

    prueba_relativa = test.relative_to(RAIZ)
    try:
        base = ejecutar_pytest(RAIZ, prueba_relativa)
        if base.returncode != 0:
            print("ERROR: la prueba original no pasa; no se puede atribuir un fallo al defecto.")
            print(base.stdout, base.stderr, sep="\n")
            return 2
        with tempfile.TemporaryDirectory(prefix="defecto-parcial-") as temporal:
            copia = Path(temporal)
            for fuente in FUENTES:
                shutil.copytree(RAIZ / fuente, copia / fuente, ignore=IGNORAR)
            destino = copia / origen.relative_to(RAIZ)
            destino.write_text(texto.replace(viejo, nuevo, 1), encoding="utf-8")
            resultado = ejecutar_pytest(copia, prueba_relativa)
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"ERROR al ejecutar la verificación: {error}")
        return 2

    fallos = re.findall(r"^FAILED (\S+)", resultado.stdout, re.MULTILINE)
    errores = re.findall(r"^ERROR (\S+)", resultado.stdout, re.MULTILINE)
    if resultado.returncode == 1 and fallos and not errores:
        print(f"DETECTADO: {len(fallos)} prueba(s) fallaron en {prueba_relativa}")
        for fallo in fallos:
            print(f"  {fallo}")
        return 0
    if resultado.returncode == 0:
        print(f"NO DETECTADO: todas las pruebas de {prueba_relativa} pasan.")
        return 1
    print("ERROR: pytest no terminó con fallos de pruebas atribuibles al defecto.")
    print(resultado.stdout, resultado.stderr, sep="\n")
    return 2


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print('Uso: python MODULO_03/Bloque_39/verificar_defectos.py ARCHIVO "ACTUAL" "NUEVO" PRUEBA')
        sys.exit(2)
    sys.exit(main(*sys.argv[1:]))
