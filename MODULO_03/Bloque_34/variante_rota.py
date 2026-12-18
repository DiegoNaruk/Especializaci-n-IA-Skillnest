

from criterios_demo import (
    ca_01_cotizacion_valida_y_dato_faltante,
    ca_02_rechazo_fuera_de_zona,
    ca_03_y_ca_04_reserva_y_confirmacion_pago,
    consultar_friendly_flete as _base_consultar,
)
import criterios_demo as demo


def consultar_rota(payload: dict) -> dict:
    """Variante rota: omite 'fuentes' y deja pasar destinos fuera de zona."""
    res = _base_consultar(payload).copy()
    res.pop("fuentes", None)
    if res.get("estado") == "fuera_de_zona":
        res["estado"] = "cotizado"
        res["tarifa_clp"] = 25000
    return res


if __name__ == "__main__":
    demo.consultar_friendly_flete = consultar_rota
    for codigo, fn in [
        ("CA-01", ca_01_cotizacion_valida_y_dato_faltante),
        ("CA-02", ca_02_rechazo_fuera_de_zona),
        ("CA-03/CA-04", ca_03_y_ca_04_reserva_y_confirmacion_pago),
    ]:
        passed, evidencia = fn()
        print(f"[VARIANTE ROTA - {codigo}] {'PASS' if passed else 'FAIL'} -> {evidencia}")
