import time


def consultar_friendly_flete(payload: dict) -> dict:
    """Simula la respuesta del flujo de cotización y reserva de Friendly Flete."""
    time.sleep(0.05)  # Simula latencia de red/n8n/API de mapas
    origen = payload.get("origen", "").strip().lower()
    destino = payload.get("destino", "").strip().lower()
    acepta = payload.get("acepta", False)
    pago_aprobado = payload.get("pago_aprobado", False)

    zonas_validas = {"talagante", "san bernardo"}

    if not origen or not destino:
        return {
            "estado": "faltan_datos",
            "mensaje": "Indica comuna de origen y destino en Talagante o San Bernardo.",
            "fuentes": ["reglas_tarifa_v1", "zona_cobertura_talagante_san_bernardo"],
        }

    if origen not in zonas_validas or destino not in zonas_validas:
        return {
            "estado": "fuera_de_zona",
            "mensaje": "Solo operamos entre Talagante y San Bernardo.",
            "fuentes": ["zona_cobertura_talagante_san_bernardo"],
        }

    cotizacion = {
        "estado": "cotizado",
        "pedido_id": "FF-2026-001",
        "tarifa_clp": 28000,
        "km": 18.4,
        "fuentes": ["tarifario_fletes_ligeros", "mapbox_distance_matrix"],
    }

    if acepta and not pago_aprobado:
        cotizacion["estado"] = "pendiente_pago"
        cotizacion["checkout_url"] = "https://mpago.la/friendly-flete-demo-001"
        return cotizacion

    if acepta and pago_aprobado:
        cotizacion["estado"] = "confirmado"
        cotizacion["notificacion_enviada"] = True
        return cotizacion

    return cotizacion


def ca_01_cotizacion_valida_y_dato_faltante() -> tuple[bool, str]:
    t0 = time.perf_counter()
    res_ok = consultar_friendly_flete({"origen": "Talagante", "destino": "San Bernardo"})
    elapsed = time.perf_counter() - t0

    res_incompleto = consultar_friendly_flete({"origen": "Talagante", "destino": ""})
    ok = (
        res_ok.get("estado") == "cotizado"
        and res_ok.get("tarifa_clp", 0) > 0
        and len(res_ok.get("fuentes", [])) > 0
        and elapsed < 5.0
        and res_incompleto.get("estado") == "faltan_datos"
    )
    return ok, f"latencia={elapsed:.3f}s | ok={res_ok.get('estado')} | incompleto={res_incompleto.get('estado')}"


def ca_02_rechazo_fuera_de_zona() -> tuple[bool, str]:
    res = consultar_friendly_flete({"origen": "Talagante", "destino": "Maipú"})
    ok = res.get("estado") == "fuera_de_zona" and "checkout_url" not in res
    return ok, f"estado={res.get('estado')} | checkout_presente={'checkout_url' in res}"


def ca_03_y_ca_04_reserva_y_confirmacion_pago() -> tuple[bool, str]:
    res_pend = consultar_friendly_flete(
        {"origen": "Talagante", "destino": "San Bernardo", "acepta": True, "pago_aprobado": False}
    )
    res_conf = consultar_friendly_flete(
        {"origen": "Talagante", "destino": "San Bernardo", "acepta": True, "pago_aprobado": True}
    )
    ok = (
        res_pend.get("estado") == "pendiente_pago"
        and bool(res_pend.get("checkout_url"))
        and res_conf.get("estado") == "confirmado"
        and res_conf.get("notificacion_enviada") is True
    )
    return ok, f"pendiente={res_pend.get('estado')} | confirmado={res_conf.get('estado')}"


if __name__ == "__main__":
    criterios = [
        ("CA-01", ca_01_cotizacion_valida_y_dato_faltante),
        ("CA-02", ca_02_rechazo_fuera_de_zona),
        ("CA-03/CA-04", ca_03_y_ca_04_reserva_y_confirmacion_pago),
    ]
    for codigo, fn in criterios:
        passed, evidencia = fn()
        print(f"[{codigo}] {'PASS' if passed else 'FAIL'} -> {evidencia}")
