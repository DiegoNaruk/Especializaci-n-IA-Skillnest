import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from MODULO_03.Bloque_39 import cadena
from MODULO_03.Bloque_39.contratos import ContratoIncumplido


app = FastAPI(title="Diagnóstico de cadena simulada")
logger = logging.getLogger("uvicorn.error")


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    consulta: str = Field(min_length=3, max_length=500)


@app.exception_handler(ContratoIncumplido)
async def contrato_incumplido(request: Request, error: ContratoIncumplido) -> JSONResponse:
    logger.error("Error interno en %s %s: %s", request.method, request.url.path, error)
    return JSONResponse(
        status_code=500,
        content={"codigo": "error_interno", "mensaje": "Ocurrió un error inesperado."},
    )


@app.get("/salud")
def salud() -> dict[str, str]:
    return {"estado": "ok", "modelo": "simulado"}


@app.post("/consulta")
def consultar(consulta: Consulta) -> dict[str, object]:
    respuesta, fuentes = cadena.ejecutar(consulta.consulta)
    return {"respuesta": respuesta, "fuentes": fuentes}
