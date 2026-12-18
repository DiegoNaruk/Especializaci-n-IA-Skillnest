"""Cruza decisiones, limitaciones, riesgos y evidencia de transferencia."""

from collections import Counter
from pathlib import Path
import re
import sys

from MODULO_03.Bloque_42.ejecutar_matriz import cargar
from MODULO_03.Bloque_43.alucinaciones import SONDAS
from MODULO_03.Bloque_43.ataques import ATAQUES
from MODULO_03.Bloque_43.riesgos import RIESGOS
import transferencia
import verificar_transferencia


RAIZ = Path(__file__).resolve().parents[2]
DOCUMENTOS = Path(__file__).resolve().parent / "docs"
DECISIONES = DOCUMENTOS / "decisiones.md"
LIMITACIONES = DOCUMENTOS / "limitaciones.md"
README = RAIZ / "README.md"
CAMPOS = ("Estado", "Contexto", "Decisión", "Alternativas descartadas", "Costo")
ID_D = re.compile(r"(?<![\w-])D-\d{2,}(?![\w-])")
ID_L = re.compile(r"(?<![\w-])LIM-\d{2,}(?![\w-])")


def leer_decisiones(ruta: Path = DECISIONES) -> dict[str, dict[str, str]]:
    resultado: dict[str, dict[str, str]] = {}
    identificador = actual = None
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        cabecera = re.fullmatch(r"## (D-\d{2,})\s+.+", linea)
        if cabecera:
            identificador = cabecera.group(1)
            if identificador in resultado:
                raise ValueError(f"{identificador}: decisión repetida")
            resultado[identificador] = {}
            actual = None
            continue
        if linea.startswith("## "):
            identificador = actual = None
        campo = re.match(r"- \*\*(.+?):\*\*\s*(.*)", linea)
        if identificador and campo:
            actual = campo.group(1)
            if actual in resultado[identificador]:
                raise ValueError(f"{identificador}: campo repetido {actual}")
            resultado[identificador][actual] = campo.group(2).strip()
        elif identificador and actual and linea.startswith("  "):
            resultado[identificador][actual] += " " + linea.strip()
    return resultado


def leer_limitaciones(ruta: Path = LIMITACIONES) -> dict[str, dict[str, str]]:
    filas: dict[str, dict[str, str]] = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if not re.match(r"^\s*(?:\|\s*)?LIM-", linea):
            continue
        partes = re.split(r"(?<!\\)\|", linea.strip())
        celdas = [celda.strip().replace(r"\|", "|") for celda in partes[1:-1]]
        if (not linea.lstrip().startswith("|") or not linea.rstrip().endswith("|")
                or len(celdas) != 6 or not ID_L.fullmatch(celdas[0])):
            raise ValueError(f"fila de limitación inválida: {linea}")
        identificador = celdas[0]
        if identificador in filas:
            raise ValueError(f"{identificador}: limitación repetida")
        filas[identificador] = dict(zip(("que", "origen", "riesgo", "efecto", "decision"), celdas[1:], strict=True))
    return filas


def declaradas() -> set[str]:
    origenes = {f"ataques:{a['id']}" for a in ATAQUES if a.get("limitacion")}
    origenes.update(f"alucinaciones:{s['id']}" for s in SONDAS if s.get("decision"))
    for nombre in ("matriz_modelo", "matriz_pruebas"):
        origenes.update(
            f"{nombre}:{e['id']}" for e in cargar(nombre)
            if e.get("hallazgo", {}).get("clasificacion") == "limitacion"
        )
    origenes.update(
        f"transferencia:{o['id']}" for o in transferencia.OBSERVACIONES if o.get("causa") == "producto"
    )
    return origenes


def decisiones_completas(decisiones: dict[str, dict[str, str]]) -> tuple[bool, str]:
    errores = []
    if len(decisiones) < 5:
        errores.append(f"hay {len(decisiones)} decisiones; se requieren cinco")
    for identificador, campos in decisiones.items():
        faltan = [campo for campo in CAMPOS if not campos.get(campo, "").strip()]
        if faltan:
            errores.append(f"{identificador}: faltan {', '.join(faltan)}")
        if campos.get("Estado") not in ("vigente", "reemplazada"):
            errores.append(f"{identificador}: estado inválido")
    return (False, "; ".join(errores)) if errores else (True, f"{len(decisiones)} decisiones completas")


def costos_reales(decisiones: dict[str, dict[str, str]]) -> tuple[bool, str]:
    errores = [
        f"{identificador}: {campo} demasiado corto"
        for identificador, campos in decisiones.items()
        for campo in ("Alternativas descartadas", "Costo") if len(campos.get(campo, "").strip()) < 30
    ]
    return (False, "; ".join(errores)) if errores else (True, "alternativas y costos descritos")


def readme_cita(decisiones: dict[str, dict[str, str]], texto: str) -> tuple[bool, str]:
    citadas = set(ID_D.findall(texto))
    vigentes = {identificador for identificador, campos in decisiones.items() if campos.get("Estado") == "vigente"}
    errores = [f"el README no cita {i}" for i in sorted(vigentes - citadas)]
    errores += [f"el README cita {i} y no existe" for i in sorted(citadas - decisiones.keys())]
    for ruta in (DECISIONES.relative_to(RAIZ).as_posix(), LIMITACIONES.relative_to(RAIZ).as_posix()):
        if not re.search(r"\]\(" + re.escape(ruta) + r"(?:#[^)]*)?\)", texto):
            errores.append(f"el README no enlaza {ruta}")
    return (False, "; ".join(errores)) if errores else (True, f"{len(vigentes)} decisiones vigentes citadas")


def origenes(fila: dict[str, str]) -> list[str]:
    return [origen.strip() for origen in fila["origen"].split(",")]


def limitaciones_completas(filas: dict[str, dict[str, str]]) -> tuple[bool, str]:
    registrados = [origen for fila in filas.values() for origen in origenes(fila)]
    cuentas = Counter(registrados)
    en_codigo = declaradas()
    errores = [f"{origen} se declara y no está registrado" for origen in sorted(en_codigo - cuentas.keys())]
    errores += [f"{origen} está registrado y no se declara" for origen in sorted(cuentas.keys() - en_codigo)]
    errores += [f"{origen} está repetido" for origen, cantidad in cuentas.items() if cantidad > 1]
    if not filas:
        errores.append("no hay limitaciones registradas")
    return (False, "; ".join(errores)) if errores else (True, f"{len(en_codigo)} orígenes en {len(filas)} limitaciones")


def limitaciones_utiles(filas: dict[str, dict[str, str]]) -> tuple[bool, str]:
    riesgos = {riesgo["id"]: riesgo for riesgo in RIESGOS}
    errores = []
    for identificador, fila in filas.items():
        for campo in ("que", "origen", "riesgo", "efecto", "decision"):
            if not fila[campo].strip():
                errores.append(f"{identificador}: falta {campo}")
        for campo in ("efecto", "decision"):
            if len(fila[campo].strip()) < 30:
                errores.append(f"{identificador}: {campo} demasiado corto")
        riesgo = riesgos.get(fila["riesgo"])
        if riesgo is None:
            errores.append(f"{identificador}: riesgo inexistente {fila['riesgo']}")
            continue
        if riesgo["estado"] not in ("parcial", "pendiente"):
            errores.append(f"{identificador}: el riesgo {riesgo['id']} no refleja un límite pendiente")
        for origen in origenes(fila):
            prefijo, separador, corto = origen.partition(":")
            if not separador or not prefijo or not corto:
                errores.append(f"{identificador}: origen inválido {origen!r}")
            elif corto not in riesgo["limites"]:
                errores.append(f"{identificador}: {riesgo['id']} no lista {corto}")
    return (False, "; ".join(errores)) if errores else (True, "efecto, decisión y riesgo vinculados")


def readme_limitaciones(filas: dict[str, dict[str, str]], texto: str) -> tuple[bool, str]:
    citadas = set(ID_L.findall(texto))
    errores = [f"el README no menciona {i}" for i in sorted(filas.keys() - citadas)]
    errores += [f"el README menciona {i} y no existe" for i in sorted(citadas - filas.keys())]
    return (False, "; ".join(errores)) if errores else (True, f"{len(filas)} limitaciones citadas")


def transferencia_registrada(filas: dict[str, dict[str, str]]) -> tuple[bool, str]:
    for comprobar in (
        verificar_transferencia.estructura, verificar_transferencia.meta_cumplida,
        verificar_transferencia.preguntas_coherentes, verificar_transferencia.arreglos_aplicados,
        verificar_transferencia.productos_declarados, verificar_transferencia.registro_vigente,
    ):
        ok, detalle = comprobar()
        if not ok:
            return False, f"prueba de transferencia pendiente: {detalle}"
    errores = []
    for observacion in transferencia.OBSERVACIONES:
        if observacion["causa"] != "producto":
            continue
        referencia = observacion.get("ref", "")
        fila = filas.get(referencia)
        if fila is None or f"transferencia:{observacion['id']}" not in origenes(fila):
            errores.append(f"{observacion['id']}: {referencia or 'sin referencia'} no registra el origen")
    return (False, "; ".join(errores)) if errores else (True, "observaciones de producto registradas")


def main() -> int:
    try:
        decisiones = leer_decisiones()
        filas = leer_limitaciones()
        texto = README.read_text(encoding="utf-8")
        comprobaciones = [
            ("DEC-1", decisiones_completas(decisiones)),
            ("DEC-2", costos_reales(decisiones)),
            ("DEC-3", readme_cita(decisiones, texto)),
            ("DEC-4", limitaciones_completas(filas)),
            ("DEC-5", limitaciones_utiles(filas)),
            ("DEC-6", readme_limitaciones(filas, texto)),
            ("DEC-7", transferencia_registrada(filas)),
        ]
    except (OSError, UnicodeError, ValueError, ImportError, AttributeError) as error:
        print(f"No se pudo verificar: {error}", file=sys.stderr)
        return 2
    for codigo, (ok, detalle) in comprobaciones:
        print(f"{'PASA' if ok else 'FALLA'} {codigo} -> {detalle}")
    pasan = sum(ok for _, (ok, _) in comprobaciones)
    print(f"\n{pasan} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if pasan == len(comprobaciones) else 1


if __name__ == "__main__":
    raise SystemExit(main())
