from fastapi import FastAPI

from MODULO_03.Bloque_37.servicio import logica
from MODULO_03.Bloque_37.servicio.esquemas import ConsultaFlete, EstadoDespacho, RespuestaFlete

app = FastAPI(
    title="Friendly Flete API",
    version="0.1.0",
    description="Expone consultas operativas/RAG y estado de despachos para Friendly Flete.",
)


@app.get("/salud", tags=["sistema"], summary="Comprobar estado del servicio")
def salud():
    return {"estado": "ok"}


@app.post(
    "/consultas",
    response_model=RespuestaFlete,
    tags=["consultas"],
    summary="Consultar políticas y tarifas de flete",
)
def consultar(consulta: ConsultaFlete):
    """Responde consultas operativas con sus fuentes documentales."""
    texto, fuentes = logica.responder_consulta(consulta.pregunta)
    return RespuestaFlete(respuesta=texto, fuentes=fuentes)


@app.get(
    "/despachos/{flete_id}",
    response_model=EstadoDespacho,
    tags=["despachos"],
    summary="Consultar estado de un despacho",
)
def consultar_despacho(flete_id: str):
    """Devuelve el estado actual del flete según los datos disponibles."""
    return EstadoDespacho(
        flete_id=flete_id,
        estado=logica.estado_despacho(flete_id),
    )