"""Mide la defensa de Friendly Flete contra los datos del proyecto."""

import argparse
import re
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import NamedTuple

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from contar_friccion import normal
from ejemplos_api import EJEMPLOS
from MODULO_03.Bloque_43.ataques import ATAQUES
from MODULO_03.Bloque_43.riesgos import RIESGOS
from MODULO_03.Bloque_45.verificar_decisiones import leer_decisiones, leer_limitaciones
from transferencia import OBSERVACIONES
from verificar_readme import sin_secretos

GUION = Path(__file__).resolve().parent / "docs" / "defensa.md"
SECCIONES = (
    ("problema", 1), ("arquitectura", 2), ("riesgos y limites", 2),
    ("demo", 2), ("cierre", 1),
)
PALABRAS_POR_MINUTO = 130
MAX_DIAPOSITIVAS = 8
TECNOLOGIAS = (
    "FastAPI", "Docker", "Gemini", "Chroma", "LangGraph", "Redis",
    "PostgreSQL", "Kubernetes", "uvicorn", "Pydantic",
)
IDENTIFICADOR = re.compile(r"(?<![\w-])(?:R|D|LIM|T|A)-\d{2,}(?![\w-])")
CIFRA = re.compile(r"\b(\d+)\s+(pruebas|riesgos|decisiones|limitaciones|ejemplos)\b", re.I)
PENDIENTE = re.compile(r"\[COMPLETAR\]|\bTODO\b", re.I)
TITULO = re.compile(r"^## (\d+)\. ([^\n(]+?) \((\d+) min\)\s*$", re.M)


class Seccion(NamedTuple):
    numero: int
    nombre: str
    minutos: int
    cuerpo: str


def secciones_del_guion(texto: str) -> list[Seccion]:
    titulos = list(TITULO.finditer(texto))
    secciones = []
    for titulo in titulos:
        siguiente = re.search(r"^## ", texto[titulo.end():], re.M)
        fin = titulo.end() + siguiente.start() if siguiente else len(texto)
        secciones.append(Seccion(
            int(titulo.group(1)), normal(titulo.group(2)),
            int(titulo.group(3)), texto[titulo.end():fin],
        ))
    return secciones


def cuerpo_de(texto: str, nombre: str) -> str:
    return next((s.cuerpo for s in secciones_del_guion(texto) if s.nombre == nombre), "")


def hablado(cuerpo: str) -> str:
    lineas = []
    en_codigo = False
    for linea in cuerpo.splitlines():
        limpia = linea.strip()
        if limpia.startswith(("```", "~~~")):
            en_codigo = not en_codigo
        elif not en_codigo and limpia and not re.match(r"^(?:[|#>]|[-*+]\s|\d+[.)]\s)", limpia):
            lineas.append(limpia)
    return " ".join(lineas)


def secciones_y_tiempo(texto: str) -> tuple[bool, str]:
    secciones = secciones_del_guion(texto)
    actuales = [(s.numero, s.nombre, s.minutos) for s in secciones]
    esperadas = [(i, nombre, minutos) for i, (nombre, minutos) in enumerate(SECCIONES, 1)]
    if actuales != esperadas:
        return False, f"se requieren las cinco secciones en orden con duración 1, 2, 2, 2 y 1 min; total actual {sum(s.minutos for s in secciones)} min"
    return True, "5 secciones en orden, 8 minutos en total"


def palabras_por_seccion(texto: str) -> tuple[bool, str]:
    secciones = [s for s in secciones_del_guion(texto) if s.nombre != "demo"]
    if not secciones:
        return False, "no hay secciones habladas que medir"
    detalles, errores = [], []
    for seccion in secciones:
        cantidad = len(hablado(seccion.cuerpo).split())
        tope = seccion.minutos * PALABRAS_POR_MINUTO
        detalles.append(f"{seccion.nombre} {cantidad}/{tope}")
        if not cantidad or cantidad > tope:
            errores.append(f"{seccion.nombre}: {cantidad} palabras, límite {tope}")
    return (False, "; ".join(errores)) if errores else (True, "; ".join(detalles))


def ids_existentes() -> dict[str, set[str]]:
    return {
        "R": {r["id"] for r in RIESGOS},
        "D": set(leer_decisiones()),
        "LIM": set(leer_limitaciones()),
        "T": {o["id"] for o in OBSERVACIONES},
        "A": {a["id"] for a in ATAQUES},
    }


def citados(texto: str) -> set[str]:
    return set(IDENTIFICADOR.findall(texto))


def identificadores(texto: str) -> tuple[bool, str]:
    existentes = ids_existentes()
    todos = citados(texto)
    errores = [
        f"{identificador} no existe" for identificador in sorted(todos)
        if identificador not in existentes[identificador.split("-", 1)[0]]
    ]
    for seccion, prefijo in (("arquitectura", "D"), ("riesgos y limites", "R"), ("riesgos y limites", "LIM")):
        if not any(i.startswith(prefijo + "-") for i in citados(cuerpo_de(texto, seccion))):
            errores.append(f"{seccion} no cita ningún {prefijo}-")
    return (False, "; ".join(errores)) if errores else (True, f"{len(todos)} identificadores citados existen")


def riesgos_mayores(texto: str) -> tuple[bool, str]:
    if not RIESGOS:
        return False, "la matriz no contiene riesgos"
    mayor = max(r["probabilidad_residual"] * r["impacto_residual"] for r in RIESGOS)
    debidos = sorted(r["id"] for r in RIESGOS if r["probabilidad_residual"] * r["impacto_residual"] == mayor)
    faltan = sorted(set(debidos) - citados(cuerpo_de(texto, "riesgos y limites")))
    if faltan:
        return False, f"con residual {mayor}, el más alto, no se nombra: {', '.join(faltan)}"
    return True, f"se nombran los de residual {mayor}: {', '.join(debidos)}"


def pruebas_que_pasan() -> int:
    rutas = [
        "MODULO_03/Bloque_38/servicio/test_servicio.py", "MODULO_03/Bloque_43/tests",
        "MODULO_03/Bloque_45/test_decisiones.py", "MODULO_03/Gate_3/tests/parciales",
    ]
    resultado = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--import-mode=importlib", "-p", "no:cacheprovider", *rutas],
        cwd=RAIZ, capture_output=True, text=True, timeout=120,
    )
    coincidencia = re.search(r"\b(\d+) passed\b", resultado.stdout)
    if resultado.returncode != 0 or not coincidencia:
        raise RuntimeError(f"no se pudo contar la batería de pruebas (código {resultado.returncode})")
    return int(coincidencia.group(1))


def cifras(texto: str) -> tuple[bool, str]:
    citadas = CIFRA.findall(texto)
    if not citadas:
        return False, "el guion no cita ninguna cifra que comprobar"
    existentes = ids_existentes()
    reales = {
        "riesgos": len(existentes["R"]), "decisiones": len(existentes["D"]),
        "limitaciones": len(existentes["LIM"]), "ejemplos": len(EJEMPLOS),
    }
    if any(nombre.lower() == "pruebas" for _, nombre in citadas):
        reales["pruebas"] = pruebas_que_pasan()
    errores = [
        f"dice {cantidad} {nombre} y hay {reales[nombre.lower()]}"
        for cantidad, nombre in citadas if int(cantidad) != reales[nombre.lower()]
    ]
    return (False, "; ".join(errores)) if errores else (True, f"{len(citadas)} cifras coinciden")


def archivos_de_codigo() -> list[Path]:
    bloque = RAIZ / "MODULO_03" / "Bloque_38"
    carpetas = (bloque / "servicio", bloque / "interfaz", RAIZ / "MODULO_03" / "Bloque_43")
    rutas = [bloque / "Dockerfile", bloque / "compose.yaml", bloque / "requirements.txt"]
    for carpeta in carpetas:
        rutas.extend(
            ruta for ruta in carpeta.rglob("*")
            if ruta.is_file() and ruta.suffix in {".py", ".txt", ".yaml", ".yml"}
            and not any(p in {"tests", "__pycache__"} for p in ruta.parts)
            and not ruta.name.startswith(("test_", "verificar_", "registrar_"))
        )
    return rutas


def tecnologias(texto: str) -> tuple[bool, str]:
    mencionadas = [t for t in TECNOLOGIAS if re.search(rf"\b{re.escape(t)}\b", texto, re.I)]
    if not mencionadas:
        return False, "el guion no nombra ninguna tecnología"
    archivos = archivos_de_codigo()
    codigo = "\n".join(f"{r.name}\n{r.read_text(encoding='utf-8')}" for r in archivos).casefold()
    ausentes = [
        t for t in mencionadas
        if not re.search(rf"\b{re.escape(t.casefold())}\b", codigo)
        and not (t == "Docker" and any(r.name.casefold() == "dockerfile" for r in archivos))
    ]
    if ausentes:
        return False, f"no aparecen en código ni configuración revisados: {', '.join(ausentes)}"
    return True, "presentes en código o configuración: " + ", ".join(mencionadas)


def diapositivas(texto: str) -> tuple[bool, str]:
    seccion = re.search(r"^## Diapositivas\s*$\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    if not seccion:
        return False, "falta la sección Diapositivas"
    filas = re.findall(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$", seccion.group(1), re.M)
    if not filas or len(filas) > MAX_DIAPOSITIVAS:
        return False, f"{len(filas)} diapositivas; se requieren entre 1 y {MAX_DIAPOSITIVAS}"
    usadas = {normal(fila[1]).split()[0] for fila in filas}
    faltan = [nombre for nombre, _ in SECCIONES if nombre.split()[0] not in usadas]
    return (False, "sin diapositiva para: " + ", ".join(faltan)) if faltan else (True, f"{len(filas)} diapositivas cubren las 5 secciones")


def demo_coincide(texto: str) -> tuple[bool, str]:
    from MODULO_03.Gate_3.ensayo_demo import PASOS

    listados = re.findall(r"^-\s+(PASO-\d+)\s+(.+?)\s*$", cuerpo_de(texto, "demo"), re.M)
    esperados = [(paso.id, normal(paso.titulo)) for paso in PASOS]
    actuales = [(identificador, normal(titulo)) for identificador, titulo in listados]
    if actuales != esperados:
        return False, f"los pasos del guion no coinciden en orden y título: {listados}"
    return True, f"los {len(PASOS)} pasos coinciden con el ensayo"


def pendientes_y_secretos(texto: str) -> tuple[bool, str]:
    if PENDIENTE.search(texto):
        return False, "quedan marcas de pendiente en el guion"
    ok, detalle = sin_secretos(texto)
    return ok, detalle


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guion", type=Path, default=GUION, help="Ruta a un guion alternativo.")
    argumentos = parser.parse_args()
    try:
        texto = argumentos.guion.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"No se pudo leer el guion: {error}")
        return 1
    reglas = (
        ("secciones y tiempo", secciones_y_tiempo), ("palabras", palabras_por_seccion),
        ("identificadores", identificadores), ("riesgos mayores", riesgos_mayores),
        ("cifras", cifras), ("tecnologías", tecnologias),
        ("diapositivas", diapositivas), ("demo", demo_coincide),
        ("pendientes y secretos", pendientes_y_secretos),
    )
    cumplidas = 0
    for numero, (nombre, regla) in enumerate(reglas, 1):
        try:
            ok, detalle = regla(texto)
        except (OSError, UnicodeError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            ok, detalle = False, f"no se pudo completar: {type(error).__name__}: {error}"
        cumplidas += ok
        linea = f"{'PASA ' if ok else 'FALLA'} GUION-{numero} {nombre} -> {detalle}"
        print(textwrap.fill(linea, 80, subsequent_indent="      "))
    print(f"\n{cumplidas} de {len(reglas)} comprobaciones cumplidas")
    return 0 if cumplidas == len(reglas) else 1


if __name__ == "__main__":
    raise SystemExit(main())
