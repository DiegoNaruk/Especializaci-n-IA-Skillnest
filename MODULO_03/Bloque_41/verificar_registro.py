"""Comprueba la estructura y coherencia de la evidencia de ejecución."""

import re
import subprocess
import sys
from pathlib import Path

from MODULO_03.Bloque_38.buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from MODULO_03.Bloque_40.escenarios import ESCENARIOS
from MODULO_03.Bloque_41.registrar_ejecucion import FIN, INICIO, RAIZ, REGISTRO


SECCIONES = ("Qué se observó", "Qué no se probó", "Siguiente paso")
MINIMO_CARACTERES = 40
COMMIT = re.compile(
    r"^\| Commit y estado del repositorio \| ([0-9a-f]{7,40}) \(([^)]*)\) \|$",
    re.MULTILINE,
)
CIFRA = re.compile(r"^- Escenarios: (\d+) de (\d+) cumplidos\b", re.MULTILINE)
PRUEBAS = re.compile(r"^- Pruebas automáticas: (\d+) pasan, (\d+) fallan\b", re.MULTILINE)
FILA = re.compile(r"^\| (E-\d+) \| ([^|]+) \| ([^|]+) \|$", re.MULTILINE)
VERIFICADOR = {
    "MODULO_03/Bloque_41/verificar_registro.py",
    "MODULO_03/Bloque_41/test_verificar_registro.py",
}
ALCANCE = (
    "verificar_servicio.py",
    "requirements.txt",
    "pyproject.toml",
    "pytest.ini",
    "setup.cfg",
    "tox.ini",
    "conftest.py",
    "MODULO_03/Bloque_35/actividad/",
    "MODULO_03/Bloque_36/",
    "MODULO_03/Bloque_37/servicio/",
    "MODULO_03/Bloque_38/",
    "MODULO_03/Bloque_39/",
    "MODULO_03/Bloque_40/",
    "MODULO_03/Bloque_41/registrar_ejecucion.py",
    "MODULO_03/Bloque_41/test_registrar_ejecucion.py",
)


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args], cwd=RAIZ, capture_output=True, text=True, check=False, timeout=30
    )


def seccion(texto: str, titulo: str) -> str | None:
    patron = rf"^## {re.escape(titulo)}[ \t]*\n(.*?)(?=^## |\Z)"
    coincidencia = re.search(patron, texto, re.MULTILINE | re.DOTALL)
    return coincidencia.group(1).strip() if coincidencia else None


def estructura(texto: str) -> tuple[bool, str]:
    if texto.count(INICIO) != 1 or texto.count(FIN) != 1 or texto.index(INICIO) > texto.index(FIN):
        return False, "se requiere un par de marcas automáticas en orden"
    manual = texto.split(FIN, 1)[1]
    faltan = [
        titulo for titulo in SECCIONES
        if seccion(manual, titulo) is None
        or len(re.findall(rf"^## {re.escape(titulo)}[ \t]*$", texto, re.MULTILINE)) != 1
    ]
    if faltan:
        return False, f"faltan o están duplicadas las secciones manuales: {faltan}"
    return True, "zona automática y tres secciones manuales"


def manual_completo(texto: str) -> tuple[bool, str]:
    manual = texto.split(FIN, 1)[1] if FIN in texto else ""
    problemas = []
    for titulo in SECCIONES:
        cuerpo = seccion(manual, titulo) or ""
        if "[COMPLETAR]" in cuerpo:
            problemas.append(f"'{titulo}' sigue sin completar")
        elif len(cuerpo) < MINIMO_CARACTERES:
            problemas.append(f"'{titulo}' tiene menos de {MINIMO_CARACTERES} caracteres")
    return (False, "; ".join(problemas)) if problemas else (True, "las tres secciones están escritas")


def es_codigo_ejecutado(ruta: str) -> bool:
    partes = Path(ruta).parts
    if ruta in VERIFICADOR or ruta.endswith((".md", ".pyc", ".pyo")):
        return False
    if any(parte in {"docs", "__pycache__", ".pytest_cache"} for parte in partes):
        return False
    return any(
        ruta.startswith(prefijo) if prefijo.endswith("/") else ruta == prefijo
        for prefijo in ALCANCE
    )


def commit_vigente(texto: str) -> tuple[bool, str]:
    coincidencias = COMMIT.findall(texto)
    if len(coincidencias) != 1:
        return False, "falta un único commit y estado válidos"
    commit, estado = coincidencias[0]
    if estado != "sin cambios":
        return False, f"se ejecutó {estado}"
    if git("cat-file", "-e", f"{commit}^{{commit}}").returncode:
        return False, f"el commit {commit} no existe"
    if git("merge-base", "--is-ancestor", commit, "HEAD").returncode:
        return False, f"el commit {commit} no es antecesor de HEAD"
    cambios = git("diff", "--name-only", "-z", commit, "HEAD")
    if cambios.returncode:
        return False, "no se pudieron comparar los commits"
    codigo_confirmado = [ruta for ruta in cambios.stdout.split("\0") if ruta and es_codigo_ejecutado(ruta)]
    if codigo_confirmado:
        return False, f"cambió código de la ejecución: {codigo_confirmado[:3]}"
    cambios_locales: set[str] = set()
    for args in (
        ("diff", "--name-only", "-z"),
        ("diff", "--cached", "--name-only", "-z"),
        ("ls-files", "--others", "--exclude-standard", "-z"),
    ):
        resultado = git(*args)
        if resultado.returncode:
            return False, "no se pudieron comprobar los cambios locales"
        cambios_locales.update(ruta for ruta in resultado.stdout.split("\0") if ruta and es_codigo_ejecutado(ruta))
    if cambios_locales:
        return False, f"hay cambios locales en código de la ejecución: {sorted(cambios_locales)[:3]}"
    return True, f"{commit[:12]} identifica el código ejecutado"


def cifras_coherentes(texto: str) -> tuple[bool, str]:
    if INICIO not in texto or FIN not in texto or texto.index(INICIO) > texto.index(FIN):
        return False, "no se puede leer la zona automática"
    automatico = texto.split(INICIO, 1)[1].split(FIN, 1)[0]
    cifras = CIFRA.findall(automatico)
    pruebas = PRUEBAS.findall(automatico)
    if len(cifras) != 1 or len(pruebas) != 1:
        return False, "faltan cifras únicas de escenarios o pruebas"
    cumplidos, total = map(int, cifras[0])
    aprobadas, fallidas = map(int, pruebas[0])
    filas = FILA.findall(automatico)
    ids = [identificador for identificador, _, _ in filas]
    esperados = {escenario["id"]: escenario["categoria"] for escenario in ESCENARIOS}
    pasan = sum(resultado.strip() == "pasa" for _, _, resultado in filas)
    if len(ids) != total or len(set(ids)) != len(ids) or set(ids) != set(esperados):
        return False, "la tabla no contiene exactamente los escenarios definidos"
    if any(categoria.strip() != esperados[identificador] for identificador, categoria, _ in filas):
        return False, "las categorías no coinciden con los escenarios definidos"
    if total != len(ESCENARIOS) or cumplidos != pasan or cumplidos > total:
        return False, f"la tabla suma {pasan} de {len(filas)}; la cifra dice {cumplidos} de {total}"
    if fallidas or not aprobadas:
        return False, f"{aprobadas} pruebas aprobadas y {fallidas} fallidas"
    return True, f"{cumplidos} de {total}; {aprobadas} pruebas aprobadas"


def respaldos_declarados(texto: str) -> tuple[bool, str]:
    if INICIO not in texto or FIN not in texto or texto.index(INICIO) > texto.index(FIN):
        return False, "no se puede leer la zona automática"
    automatico = texto.split(INICIO, 1)[1].split(FIN, 1)[0]
    componentes = seccion(automatico, "Componentes")
    if componentes is None:
        return False, "falta la tabla de componentes"
    if not re.search(r"^\|\s*Componente\s*\|\s*Modo\s*\|\s*Detalle\s*\|$", componentes, re.MULTILINE):
        return False, "falta el encabezado de la tabla de componentes"
    filas = re.findall(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|$", componentes, re.MULTILINE)
    datos = [(nombre.strip(), modo.strip().casefold()) for nombre, modo, _ in filas
             if nombre.strip() != "Componente" and not set(nombre.strip()) <= {"-", ":"}]
    if not datos or any(modo not in {"real", "simulado", "simulada", "respaldo", "no usado", "no usada"}
                        for _, modo in datos):
        return False, "la tabla de componentes no tiene modos válidos"
    if len({nombre.casefold() for nombre, _ in datos}) != len(datos):
        return False, "hay componentes duplicados"
    respaldos = [nombre for nombre, modo in datos if modo == "respaldo"]
    if not respaldos:
        return True, "no se declaró ningún respaldo en la tabla"
    manual = texto.split(FIN, 1)[1]
    limites = (seccion(manual, "Qué no se probó") or "").casefold()
    faltan = [nombre.strip() for nombre in respaldos if nombre.strip().casefold() not in limites]
    if "respaldo" not in limites or faltan:
        return False, f"la sección de límites debe nombrar el respaldo y sus componentes: {faltan}"
    return True, f"respaldo declarado para {', '.join(nombre.strip() for nombre in respaldos)}"


def sin_secretos(texto: str) -> tuple[bool, str]:
    if CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto):
        return False, "el registro tiene forma de secreto"
    resultado = git("ls-files", "-z")
    if resultado.returncode:
        return False, "no se pudieron comprobar los archivos versionados"
    versionados = [
        ruta for ruta in resultado.stdout.split("\0") if ruta
        and (Path(ruta).name == ".env"
             or (Path(ruta).name.startswith(".env.") and Path(ruta).name != ".env.example"))
    ]
    if versionados:
        return False, f"hay {len(versionados)} archivos de entorno versionados"
    return True, "sin valores sospechosos ni archivos de entorno versionados"


COMPROBACIONES = (
    ("REG-1", "estructura del registro", estructura),
    ("REG-2", "secciones manuales escritas", manual_completo),
    ("REG-3", "commit vigente", commit_vigente),
    ("REG-4", "cifras coherentes con la tabla", cifras_coherentes),
    ("REG-5", "respaldos declarados", respaldos_declarados),
    ("REG-6", "sin secretos", sin_secretos),
)


def ejecutar() -> bool:
    try:
        texto = REGISTRO.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"FALLA REG-1 no se pudo leer el registro: {error}")
        return False
    cumplidas = 0
    for identificador, descripcion, comprobar in COMPROBACIONES:
        try:
            ok, evidencia = comprobar(texto)
        except (OSError, UnicodeError, subprocess.SubprocessError) as error:
            ok, evidencia = False, f"no se pudo comprobar: {type(error).__name__}"
        print(f"{'PASA' if ok else 'FALLA'} {identificador} {descripcion} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
