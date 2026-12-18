import json
import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
EJEMPLO = Path("MODULO_03/Bloque_38/.env.example")
ENV = Path("MODULO_03/Bloque_38/.env")
SECRETOS = re.compile(r"(?:KEY|TOKEN|SECRET|PASSWORD)", re.IGNORECASE)
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_-]{35}")
ASIGNACION = re.compile(
    r"\b([A-Z_][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)"
    r"\s*(?:=|:)\s*['\"]?([^'\"\s,#]+)",
)
ASIGNACION_PY = re.compile(
    r"\b([A-Z_][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)"
    r"\s*=\s*['\"]([^'\"]+)['\"]",
)
DIRECTORIOS_OMITIDOS = {".git", ".pytest_cache", "__pycache__", "chroma_db", "vectorstore"}
MARCADORES = {"tu_clave_real_aqui", "tu_clave_api_aqui", "clave_invalida"}
REFERENCIA = re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*(?::-?[^}]*)?\}")


def ejecutar_comando(*args):
    return subprocess.run(
        args, cwd=RAIZ, check=True, capture_output=True, text=True
    ).stdout


def buscar_en_texto(texto, ruta):
    hallazgos = []
    regla = ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
    for numero, linea in enumerate(texto.splitlines(), 1):
        if linea.lstrip().startswith("#"):
            continue
        coincidencia = regla.search(linea)
        valor = coincidencia.group(2).strip("\"'") if coincidencia else ""
        es_referencia = bool(REFERENCIA.fullmatch(valor))
        es_marcador = ruta.name in {"README.md", ".env.example"} and valor.lower() in MARCADORES
        if CLAVE_GOOGLE.search(linea) or (coincidencia and not es_referencia and not es_marcador):
            hallazgos.append(f"{ruta}:{numero}")
    return hallazgos


def archivos_limpios():
    listado = ejecutar_comando("git", "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    hallazgos = []
    for nombre in set(listado.split("\0")) - {""}:
        ruta = Path(nombre)
        if (
            any(parte in DIRECTORIOS_OMITIDOS or parte.startswith(".venv") for parte in ruta.parts)
            or ruta.name == ".env"
            or (ruta.name.startswith(".env.") and ruta.name != ".env.example")
        ):
            continue
        archivo = RAIZ / ruta
        if archivo.is_symlink() or not archivo.is_file():
            continue
        if ruta.suffix.lower() not in {".py", ".md", ".txt", ".json", ".yaml", ".yml", ".ipynb"} and ruta.name not in {"Dockerfile", "dockerfile", ".env.example"}:
            continue
        texto = archivo.read_text(encoding="utf-8")
        hallazgos.extend(buscar_en_texto(texto, ruta))
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos en: {', '.join(hallazgos[:5])}"
    return True, "sin coincidencias en archivos de texto revisados"


def env_ignorado():
    resultado = subprocess.run(
        ["git", "check-ignore", "--no-index", "-q", "--", str(ENV)],
        cwd=RAIZ, capture_output=True,
    )
    if resultado.returncode not in (0, 1):
        raise RuntimeError("no se pudo consultar git check-ignore")
    return resultado.returncode == 0, ".env ignorado por git" if resultado.returncode == 0 else ".env no esta ignorado"


def env_no_versionado():
    listado = ejecutar_comando("git", "ls-files", "-z")
    archivos = [
        nombre for nombre in listado.split("\0")
        if nombre and (Path(nombre).name == ".env" or
                       (Path(nombre).name.startswith(".env.") and Path(nombre).name != ".env.example"))
    ]
    return not archivos, "sin archivos .env versionados" if not archivos else f"{len(archivos)} archivos .env versionados"


def ejemplo_sin_valores():
    archivo = RAIZ / EJEMPLO
    if not archivo.is_file():
        return False, f"no existe {EJEMPLO}"
    nombres = []
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        if linea.lstrip().startswith("#"):
            continue
        nombre, separador, valor = linea.partition("=")
        if separador and SECRETOS.search(nombre) and valor.strip().strip("\"'"):
            nombres.append(nombre.strip())
    return not nombres, "ejemplo sin valores secretos" if not nombres else f"variables con valor: {', '.join(nombres)}"


def imagen_limpia(imagen):
    entorno = json.loads(ejecutar_comando(
        "docker", "image", "inspect", "-f", "{{json .Config.Env}}", imagen
    )) or []
    historial = ejecutar_comando("docker", "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen)
    sospechosos = [
        variable for variable in entorno
        if "=" in variable and SECRETOS.search(variable.partition("=")[0]) and variable.partition("=")[2]
    ]
    sospechosos.extend(buscar_en_texto(historial, Path("historial.txt")))
    return not sospechosos, "sin valores sospechosos en entorno ni historial" if not sospechosos else f"{len(sospechosos)} valores sospechosos en metadatos"


def ejecutar(imagen):
    pruebas = [
        ("SEC-1", "archivos sin secretos", archivos_limpios),
        ("SEC-2", ".env ignorado por git", env_ignorado),
        ("SEC-3", ".env no versionado", env_no_versionado),
        ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
        ("SEC-5", "metadatos de imagen sin secretos", lambda: imagen_limpia(imagen)),
    ]
    cumplidas = 0
    for codigo, descripcion, prueba in pruebas:
        try:
            ok, evidencia = prueba()
        except (OSError, UnicodeError, subprocess.SubprocessError, RuntimeError, json.JSONDecodeError) as error:
            ok, evidencia = False, f"no se pudo completar ({type(error).__name__})"
        print(f'{"PASA " if ok else "FALLA"} {codigo} {descripcion} -> {evidencia}')
        cumplidas += ok
    print(f"\n{cumplidas} de {len(pruebas)} comprobaciones cumplidas")
    return cumplidas == len(pruebas)


if __name__ == "__main__":
    sys.exit(0 if ejecutar(sys.argv[1] if len(sys.argv) > 1 else "friendly-flete:0.3") else 1)
