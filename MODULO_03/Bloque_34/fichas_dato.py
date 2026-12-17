


import re
from pathlib import Path

try:
    from verificar_ficha import leer_secciones
except ImportError:
    def leer_secciones(texto: str) -> dict[str, str]:
        secciones: dict[str, list[str]] = {}
        actual = "general"
        for linea in texto.splitlines():
            m = re.match(r"^#{1,3}\s+(?:\d+\.?\s*)?(.+)$", linea.strip())
            if m:
                actual = m.group(1).strip().lower()
                secciones.setdefault(actual, [])
            else:
                secciones.setdefault(actual, []).append(linea)
        return {k: "\n".join(v) for k, v in secciones.items()}


def extraer_ficha(ruta_md: str | Path) -> dict:
    texto = Path(ruta_md).read_text(encoding="utf-8")
    secciones = leer_secciones(texto)

    rf = re.findall(r"\bRF-\d+\b", texto)
    rnf = re.findall(r"\bRNF-\d+\b", texto)

    cajones = {"imprescindible": [], "deseable": [], "fuera_de_alcance": []}
    for linea in texto.splitlines():
        low = linea.lower()
        reqs = re.findall(r"\bR(?:N)?F-\d+\b", linea)
        if "imprescindible" in low:
            cajones["imprescindible"].extend(reqs)
        elif "deseable" in low:
            cajones["deseable"].extend(reqs)
        elif "fuera de alcance" in low:
            cajones["fuera_de_alcance"].extend(reqs)

    criterios = []
    for m in re.finditer(r"\bCA-\d+\b\s*\(([^)]+)\)\s*:\s*(.+)", texto):
        vinculados = re.findall(r"\bR(?:N)?F-\d+\b", m.group(1))
        criterios.append({
            "id": m.group(0).split()[0],
            "vinculados": vinculados,
            "texto": m.group(2).strip(),
        })

    h_disp_match = re.search(r"(?im)^Horas disponibles:\s*(\d+(?:\.\d+)?)\s*h\b", texto)
    if not h_disp_match:
        h_disp_match = re.search(r"(\d+(?:\.\d+)?)\s*h(?:oras)?\s+disponibles", texto, re.IGNORECASE)
    margen_match = re.search(r"(?im)^Margen de imprevistos:\s*(\d+(?:\.\d+)?)\s*h\b", texto)
    if not margen_match:
        margen_match = re.search(r"(\d+(?:\.\d+)?)\s*h(?:oras)?\s+(?:de\s+)?margen", texto, re.IGNORECASE)
    horas_disponibles = float(h_disp_match.group(1)) if h_disp_match else 0
    margen_horas = float(margen_match.group(1)) if margen_match else 0

    hitos = []
    for m in re.finditer(r"\bH\d+\b\s*\((\d+)\s*h\)\s*:\s*(.+)", texto):
        cuerpo = m.group(2).strip()
        ca_vinculados = re.findall(r"\bCA-\d+\b", cuerpo)
        req_vinculados = re.findall(r"\bR(?:N)?F-\d+\b", cuerpo)
        hitos.append({
            "id": m.group(0).split()[0],
            "horas": int(m.group(1)),
            "descripcion": cuerpo,
            "requisitos": req_vinculados,
            "criterios": ca_vinculados,
        })

    return {
        "secciones": list(secciones.keys()),
        "rf": sorted(set(rf)),
        "rnf": sorted(set(rnf)),
        "cajones": {k: sorted(set(v)) for k, v in cajones.items()},
        "criterios": criterios,
        "horas_disponibles": horas_disponibles,
        "margen_horas": margen_horas,
        "hitos": hitos,
    }
