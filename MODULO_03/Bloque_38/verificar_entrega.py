import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit


DIRECTORIO = Path(__file__).resolve().parent
RAIZ = DIRECTORIO.parents[1]
SECCIONES = (
    "Requisitos",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar que funciona",
    "Cómo detener",
    "Problemas frecuentes",
)


def configuracion():
    resultado = subprocess.run(
        ["docker", "compose", "config", "--format", "json"],
        cwd=DIRECTORIO, check=True, capture_output=True, text=True,
    )
    return json.loads(resultado.stdout)


def composicion_valida():
    servicios = configuracion()["services"]
    sin_version = [
        nombre for nombre, servicio in servicios.items()
        if not servicio.get("image")
        or ":" not in servicio["image"].rsplit("/", 1)[-1]
        or servicio["image"].endswith(":latest")
    ]
    dependencias = any(servicio.get("depends_on") for servicio in servicios.values())
    ok = len(servicios) >= 2 and not sin_version and dependencias
    return ok, f"servicios: {sorted(servicios)}; sin version: {sin_version}; dependencia: {dependencias}"


def readme_con_secciones():
    texto = (DIRECTORIO / "README.md").read_text(encoding="utf-8")
    titulos = re.findall(r"^## (.+)$", texto, re.MULTILINE)
    faltan = [seccion for seccion in SECCIONES if seccion not in titulos]
    return not faltan, f"faltan: {faltan}" if faltan else "seis secciones presentes"


def variables_documentadas():
    ejemplo = (DIRECTORIO / ".env.example").read_text(encoding="utf-8")
    readme = (DIRECTORIO / "README.md").read_text(encoding="utf-8")
    nombres = re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.MULTILINE)
    faltan = [nombre for nombre in nombres if nombre not in readme]
    return not faltan, f"sin documentar: {faltan}" if faltan else f"documentadas: {nombres}"


def archivos_existentes():
    texto = (DIRECTORIO / "README.md").read_text(encoding="utf-8")
    enlaces = re.findall(r"\[[^\]]+\]\(([^)]+)\)", texto)
    rutas = []
    for enlace in enlaces:
        destino = urlsplit(enlace)
        if not destino.scheme and destino.path:
            rutas.append(DIRECTORIO / destino.path)
    comandos = re.findall(
        r"\bMODULO_03/[\w./-]+(?:\.py|\.txt|\.yaml|/Dockerfile|/dockerfile)\b",
        texto,
    )
    rutas.extend(RAIZ / ruta for ruta in comandos)
    faltan = sorted({str(ruta.relative_to(RAIZ)) for ruta in rutas if not ruta.exists()})
    return not faltan, f"no existen: {faltan}" if faltan else f"{len(rutas)} referencias comprobadas"


def puertos_documentados():
    servicios = configuracion()["services"]
    puertos = {
        str(puerto["published"])
        for servicio in servicios.values()
        for puerto in servicio.get("ports", [])
        if "published" in puerto
    }
    readme = (DIRECTORIO / "README.md").read_text(encoding="utf-8")
    faltan = sorted(puerto for puerto in puertos if not re.search(rf"\b{re.escape(puerto)}\b", readme))
    return bool(puertos) and not faltan, f"puertos: {sorted(puertos)}; faltan: {faltan}"


def validar_revision(texto):
    errores = []
    if re.search(r"^Estado:\s*PENDIENTE", texto, re.MULTILINE | re.IGNORECASE):
        errores.append("revision marcada como pendiente")
    for campo in ("Revisor", "Repositorio revisado", "Fecha"):
        coincidencia = re.search(rf"^{campo}:\s*(.+)$", texto, re.MULTILINE)
        if not coincidencia or coincidencia.group(1).strip().upper() == "PENDIENTE":
            errores.append(f"falta {campo}")
        elif campo == "Fecha":
            try:
                date.fromisoformat(coincidencia.group(1).strip())
            except ValueError:
                errores.append("fecha invalida (usa AAAA-MM-DD)")
    if "Se siguió únicamente: README.md" not in texto:
        errores.append("falta confirmacion de uso exclusivo del README")
    estados = {}
    for numero in range(1, 7):
        criterio = f"VC-{numero}"
        coincidencia = re.search(
            rf"^- {criterio}\s+\([^)]+\):\s+(PASA|FALLA)\s+-\s+.+$",
            texto, re.MULTILINE,
        )
        if coincidencia:
            estados[criterio] = coincidencia.group(1)
        else:
            errores.append(f"{criterio} pendiente o sin evidencia")
    hallazgos = re.findall(
        r"^- Hallazgo \d+ \((VC-[1-6])\):\s+.+\n"
        r"  Decisión:\s+(aceptado|rechazado|aplazado)\s+-\s+.+$",
        texto, re.MULTILINE,
    )
    total_hallazgos = len(re.findall(r"^- Hallazgo \d+", texto, re.MULTILINE))
    if total_hallazgos != len(hallazgos):
        errores.append("hay hallazgos sin decision valida")
    citados = {criterio for criterio, _ in hallazgos}
    for criterio, estado in estados.items():
        if estado == "FALLA" and criterio not in citados:
            errores.append(f"{criterio} falla sin hallazgo")
    if not hallazgos and "Sin hallazgos" not in texto:
        errores.append("faltan hallazgos o la constancia de ausencia")
    return not errores, "; ".join(errores) if errores else f"{len(estados)} criterios y {len(hallazgos)} hallazgos"


def revision_valida():
    return validar_revision((DIRECTORIO / "docs/verificacion_cruzada.md").read_text(encoding="utf-8"))


def sin_secretos():
    resultado = subprocess.run(
        [sys.executable, "-u", str(DIRECTORIO / "buscar_secretos.py"), "friendly-flete/api:0.4"],
        cwd=RAIZ, capture_output=True, text=True,
    )
    lineas = resultado.stdout.strip().splitlines()
    evidencia = lineas[-1] if lineas else f"verificador fallo con codigo {resultado.returncode}"
    return resultado.returncode == 0, evidencia


def ejecutar():
    pruebas = [
        ("ENT-1", "composicion con dos servicios", composicion_valida),
        ("ENT-2", "README con las secciones", readme_con_secciones),
        ("ENT-3", "variables explicadas", variables_documentadas),
        ("ENT-4", "archivos citados existen", archivos_existentes),
        ("ENT-5", "puertos documentados", puertos_documentados),
        ("ENT-6", "verificacion cruzada registrada", revision_valida),
        ("ENT-7", "sin secretos", sin_secretos),
    ]
    cumplidas = 0
    for codigo, descripcion, prueba in pruebas:
        try:
            ok, evidencia = prueba()
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
            ok, evidencia = False, f"no se pudo comprobar ({type(error).__name__})"
        print(f'{"PASA " if ok else "FALLA"} {codigo} {descripcion} -> {evidencia}')
        cumplidas += ok
    print(f"\n{cumplidas} de {len(pruebas)} comprobaciones cumplidas")
    return cumplidas == len(pruebas)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
