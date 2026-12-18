from collections.abc import Callable

from fastapi.testclient import TestClient

from MODULO_03.Bloque_37.servicio.main import app


cliente = TestClient(app)
CONSULTA = "Cotiza un flete de carga liviana desde Talagante a San Bernardo"


def docs_navegables() -> tuple[bool, str]:
    docs = cliente.get("/docs")
    rutas = cliente.get("/openapi.json").json()["paths"]
    ok = docs.status_code == 200 and {"/salud", "/consulta", "/envios/{pedido_id}"} <= rutas.keys()
    return ok, f"/docs={docs.status_code}; rutas={sorted(rutas)}"


def campos_documentados() -> tuple[bool, str]:
    modelos = cliente.get("/openapi.json").json()["components"]["schemas"]
    sin_descripcion = [
        f"{nombre}.{campo}"
        for nombre in ("Consulta", "Respuesta", "TarifaDesglosada", "EstadoEnvio", "Salud")
        for campo, datos in modelos[nombre]["properties"].items()
        if "description" not in datos
    ]
    return not sin_descripcion, f"campos sin descripción: {sin_descripcion}"


def ca_01() -> tuple[bool, str]:
    respuesta = cliente.post("/consulta", json={"consulta": CONSULTA})
    datos = respuesta.json()
    ok = (
        respuesta.status_code == 200
        and {"respuesta", "tarifa_desglosada", "condiciones"} <= datos.keys()
        and datos["tarifa_desglosada"] is not None
        and bool(datos["condiciones"])
    )
    return ok, f"estado={respuesta.status_code}; respuesta={datos}"


def ca_02() -> tuple[bool, str]:
    respuesta = cliente.post("/consulta", json={"consulta": "Cotiza carga liviana desde Talagante"})
    datos = respuesta.json()
    ok = respuesta.status_code == 200 and "destino" in datos["respuesta"].lower() and datos["tarifa_desglosada"] is None
    return ok, f"respuesta={datos}"


def ca_03() -> tuple[bool, str]:
    respuesta = cliente.post("/consulta", json={"consulta": CONSULTA})
    fuentes = respuesta.json()["fuentes"]
    return respuesta.status_code == 200 and "tarifario_fletes_ligeros" in fuentes, f"fuentes={fuentes}"


def ca_04() -> tuple[bool, str]:
    respuesta = cliente.post("/consulta", json={"consulta": CONSULTA})
    envio = cliente.get("/envios/FF-001")
    tarifa = respuesta.json()["tarifa_desglosada"]["total_clp"]
    estado = envio.json()["estado"]
    ok = respuesta.status_code == 200 and envio.status_code == 200 and estado == "pendiente" and tarifa == 28000
    return ok, f"estado={estado}; tarifa={tarifa} CLP"


def consulta_desconocida() -> tuple[bool, str]:
    respuesta = cliente.post("/consulta", json={"consulta": "¿Venden cajas de cartón?"})
    datos = respuesta.json()
    ok = (
        respuesta.status_code == 200
        and set(datos) == {"respuesta", "tarifa_desglosada", "condiciones", "fuentes"}
        and datos["fuentes"] == []
        and datos["tarifa_desglosada"] is None
    )
    return ok, f"respuesta={datos}"


COMPROBACIONES: list[tuple[str, Callable[[], tuple[bool, str]]]] = [
    ("DOC-1", docs_navegables),
    ("DOC-2", campos_documentados),
    ("CA-01", ca_01),
    ("CA-02", ca_02),
    ("CA-03", ca_03),
    ("CA-04", ca_04),
    ("NEGATIVO", consulta_desconocida),
]


def verificar() -> bool:
    aprobadas = 0
    for codigo, comprobacion in COMPROBACIONES:
        try:
            ok, evidencia = comprobacion()
        except Exception as error:
            ok, evidencia = False, f"{type(error).__name__}: {error}"
        print(f"{'PASA' if ok else 'FALLA'} {codigo} -> {evidencia}")
        aprobadas += int(ok)
    print(f"\n{aprobadas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return aprobadas == len(COMPROBACIONES)


if __name__ == "__main__":
    raise SystemExit(0 if verificar() else 1)
