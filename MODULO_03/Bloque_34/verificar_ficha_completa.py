import re
import sys
from pathlib import Path

from fichas_dato import extraer_ficha
from variante_ficha import RUTA, leer_secciones, verificar


REVISION = Path(__file__).resolve().parent / "revision_alcance.md"


def verificar_criterios_y_plan(texto: str, ruta: Path) -> tuple[list[str], list[str]]:
    secciones = leer_secciones(texto)
    datos = extraer_ficha(ruta)
    errores: list[str] = []
    avisos: list[str] = []
    texto4, texto5 = secciones[4][1], secciones[5][1]
    for numero, contenido in ((4, texto4), (5, texto5)):
        if "[PENDIENTE" in contenido or "[COMPLETAR" in contenido:
            errores.append(f"la seccion {numero} todavia tiene marcas")

    existentes = set(re.findall(r"(?m)^- ((?:RF|RNF)-\d{2}):", secciones[2][1]))
    criterios = datos["criterios"]
    lineas_ca = re.findall(r"(?m)^- CA.*$", texto4)
    formato_ca = r"- CA-\d{2} \((?:RF|RNF)-\d{2}(?:, (?:RF|RNF)-\d{2})*\): .+"
    if not lineas_ca:
        errores.append("la seccion 4 no tiene criterios")
    for linea in lineas_ca:
        if not re.fullmatch(formato_ca, linea):
            errores.append(f"criterio con formato incorrecto: {linea}")
    cubiertos = set()
    ids_ca = set()
    for criterio in criterios:
        cid = criterio["id"]
        if cid in ids_ca:
            errores.append(f"criterio duplicado: {cid}")
        ids_ca.add(cid)
        for rid in criterio["vinculados"]:
            if rid not in existentes:
                errores.append(f"{cid} cubre {rid}, que no existe")
        cubiertos.update(criterio["vinculados"])
        if not re.search(r'\d|"', criterio["texto"]):
            avisos.append(f"{cid} no tiene ningun dato concreto")
    for rid in sorted(set(datos["cajones"]["imprescindible"]) | set(datos["rnf"])):
        if rid not in cubiertos:
            errores.append(f"{rid} no tiene criterio de aceptacion")

    hitos = datos["hitos"]
    lineas_hito = re.findall(r"(?m)^- H\d.*$", texto5)
    formato_hito = r"- H\d+ \(\d+ h\): .+\. Cubre: .+\. Se comprueba con: .+\."
    for linea in lineas_hito:
        if not re.fullmatch(formato_hito, linea):
            errores.append(f"hito con formato incorrecto: {linea}")
    if not 3 <= len(hitos) <= 6:
        errores.append(f"hay {len(hitos)} hitos y se piden entre 3 y 6")
    if not re.search(r"(?m)^Horas disponibles:\s*\d+(?:\.\d+)?\s*h\b", texto5) or not re.search(
        r"(?m)^Margen de imprevistos:\s*\d+(?:\.\d+)?\s*h\b", texto5
    ):
        errores.append("faltan las lineas de horas disponibles o margen")
    else:
        tope = datos["horas_disponibles"] - datos["margen_horas"]
        total = sum(h["horas"] for h in hitos)
        if total > tope:
            errores.append(f"los hitos suman {total:g} h y el tope es {tope:g} h")

    req_hitos: set[str] = set()
    ca_hitos: set[str] = set()
    ids_hitos: set[str] = set()
    for hito in hitos:
        hid = hito["id"]
        if hid in ids_hitos:
            errores.append(f"hito duplicado: {hid}")
        ids_hitos.add(hid)
        if not hito["requisitos"]:
            errores.append(f"{hid} no indica que cubre")
        if not hito["criterios"]:
            errores.append(f"{hid} no tiene criterio de aceptacion")
        for rid in hito["requisitos"]:
            if rid not in existentes:
                errores.append(f"{hid} cubre {rid}, que no existe")
        for cid in hito["criterios"]:
            if cid not in ids_ca:
                errores.append(f"{hid} usa {cid}, que no existe")
        req_hitos.update(hito["requisitos"])
        ca_hitos.update(hito["criterios"])
    for rid in sorted(set(datos["cajones"]["imprescindible"]) - req_hitos):
        errores.append(f"{rid} imprescindible sin hito que lo cubra")
    for cid in sorted(ids_ca - ca_hitos):
        errores.append(f"{cid} no lo comprueba ningun hito")
    return errores, avisos


def verificar_revision(ruta: Path = REVISION) -> list[str]:
    if not ruta.is_file():
        return [f"falta {ruta}: registra la revision cruzada"]
    texto = ruta.read_text(encoding="utf-8")
    errores = []
    if not re.search(r"(?m)^Revisor:\s*\S.*$", texto):
        errores.append("falta la persona revisora")
    if not re.search(r"(?m)^Fecha:\s*\d{4}-\d{2}-\d{2}\s*$", texto):
        errores.append("falta la fecha de revision en formato AAAA-MM-DD")
    hallazgos = re.findall(r"(?m)^- Hallazgo \d+(?: \([^)]+\))?: .+$", texto)
    decisiones = re.findall(
        r"(?m)^- Hallazgo \d+(?: \([^)]+\))?: .+\n"
        r"  Decisión: (?:aceptado|rechazado|aplazado)\b.+$",
        texto,
    )
    if len(hallazgos) < 2:
        errores.append(f"hay {len(hallazgos)} hallazgos y se piden al menos 2")
    if len(decisiones) != len(hallazgos):
        errores.append("cada hallazgo necesita su linea 'Decisión:' con explicacion")
    return errores


if __name__ == "__main__":
    if not RUTA.is_file():
        sys.exit(f"No existe {RUTA}")
    contenido = RUTA.read_text(encoding="utf-8")
    errores, avisos = verificar(contenido)
    if not errores:
        errores_adicionales, avisos_adicionales = verificar_criterios_y_plan(contenido, RUTA)
        errores.extend(errores_adicionales)
        avisos.extend(avisos_adicionales)
        errores.extend(verificar_revision())
    for aviso in avisos:
        print("AVISO:", aviso)
    for error in errores:
        print("ERROR:", error)
    if errores:
        sys.exit(f"\n{len(errores)} problema(s) por resolver")
    print("Ficha verificada: las cinco secciones son coherentes")
