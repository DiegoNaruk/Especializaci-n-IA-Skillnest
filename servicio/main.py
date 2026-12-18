from fastapi import FastAPI

from servicio import logica
from servicio.esquemas import Consulta, EstadoEnvio, Respuesta, Salud


app = FastAPI(
    title="Asistente Friendly Flete",
    version="0.1.0",
    description="Consulta de tarifas y órdenes con datos simulados, sin conexión a servicios externos.",
)


@app.get("/salud", response_model=Salud, tags=["sistema"], summary="Comprobar el servicio")
def salud() -> Salud:
    return Salud(estado="ok")


@app.post("/consulta", response_model=Respuesta, tags=["consultas"], summary="Consultar un flete")
def consultar(consulta: Consulta) -> Respuesta:
    return logica.responder(consulta.consulta)


@app.get(
    "/envios/{pedido_id}",
    response_model=EstadoEnvio,
    tags=["envios"],
    summary="Consultar una orden simulada",
)
def consultar_envio(pedido_id: str) -> EstadoEnvio:
    return logica.estado_envio(pedido_id)
