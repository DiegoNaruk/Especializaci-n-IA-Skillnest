
import sys
from pathlib import Path

from fichas_dato import extraer_ficha


def imprimir_resumen(ruta: str | Path) -> None:
    datos = extraer_ficha(ruta)

    reqs_cubiertos_ca = {req for c in datos["criterios"] for req in c["vinculados"]}
    imprescindibles = set(datos["cajones"]["imprescindible"])
    rnfs = set(datos["cajones"]["rnf"] if "rnf" in datos["cajones"] else []) | set(datos["rnf"])

    sin_ca_imprescindibles = sorted(imprescindibles - reqs_cubiertos_ca)
    sin_ca_rnf = sorted(rnfs - reqs_cubiertos_ca)

    horas_planificadas = sum(h["horas"] for h in datos["hitos"])
    tope_horas = max(0, datos["horas_disponibles"] - datos["margen_horas"])

    ca_en_hitos = {ca for h in datos["hitos"] for ca in h["criterios"]}
    todos_ca = {c["id"] for c in datos["criterios"]}
    ca_sin_hito = sorted(todos_ca - ca_en_hitos)
    hitos_sin_ca = [h["id"] for h in datos["hitos"] if not h["criterios"]]

    print("=== RESUMEN OBJETIVO DE FICHA (FRIENDLY FLETE) ===")
    print(f"RF detectados: {len(datos['rf'])} ({', '.join(datos['rf'])})")
    print(f"RNF detectados: {len(datos['rnf'])} ({', '.join(datos['rnf'])})")
    print(f"Criterios CA detectados: {len(datos['criterios'])}")
    print(f"Hitos detectados: {len(datos['hitos'])}")
    print(f"Imprescindibles sin CA: {sin_ca_imprescindibles}")
    print(f"RNF sin CA: {sin_ca_rnf}")
    print(f"Horas planificadas: {horas_planificadas} h vs Tope (disponibles - margen): {tope_horas} h")
    print(f"CA sin hito asignado: {ca_sin_hito}")
    print(f"Hitos sin CA asignado: {hitos_sin_ca}")


if __name__ == "__main__":
    archivo = (
        sys.argv[1]
        if len(sys.argv) > 1
        else Path(__file__).resolve().parent.parent / "Bloque_33" / "ficha_diseno_funcional.md"
    )
    imprimir_resumen(archivo)