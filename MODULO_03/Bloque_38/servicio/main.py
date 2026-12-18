from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from MODULO_03.Bloque_38.servicio import config, errores, logica
from MODULO_03.Bloque_38.servicio.esquemas import Consulta, ErrorRespuesta, EstadoEnvio, Respuesta, Salud


app = FastAPI(
    title="Asistente Friendly Flete",
    version="0.1.0",
    description="Consulta de tarifas y órdenes con datos simulados, sin conexión a servicios externos.",
)
errores.registrar(app)

ERRORES = {
    422: {"model": ErrorRespuesta, "description": "Entrada inválida"},
    500: {"model": ErrorRespuesta, "description": "Error interno"},
}


@app.get("/salud", response_model=Salud, tags=["sistema"], summary="Comprobar el servicio",
         responses={500: ERRORES[500]})
def salud() -> Salud:
    return Salud(
        estado="ok",
        entorno=config.entorno(),
        modelo="configurado" if config.modelo_configurado() else "sin clave",
    )


@app.post("/consulta", response_model=Respuesta, tags=["consultas"], summary="Consultar un flete",
          responses=ERRORES)
def consultar(consulta: Consulta) -> Respuesta:
    return logica.responder(consulta.consulta)


@app.get(
    "/envios/{pedido_id}",
    response_model=EstadoEnvio,
    tags=["envios"],
    summary="Consultar una orden simulada",
    responses={404: {"model": ErrorRespuesta, "description": "Orden no encontrada"}, **ERRORES},
)
def consultar_envio(
    pedido_id: Annotated[str, Path(pattern=r"(?i)^FF-\d{3}$", description="Identificador, por ejemplo FF-001.")]
) -> EstadoEnvio:
    envio = logica.estado_envio(pedido_id)
    if envio is None:
        raise HTTPException(status_code=404, detail="Orden no encontrada.")
    return envio
