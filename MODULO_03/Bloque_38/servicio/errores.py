import logging
import traceback

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from MODULO_03.Bloque_38.servicio.respaldo import ModeloNoDisponible


logger = logging.getLogger("servicio")
CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


def registrar(app: FastAPI) -> None:
    @app.exception_handler(ModeloNoDisponible)
    async def modelo_no_disponible(_request: Request, exc: ModeloNoDisponible) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={"codigo": "modelo_no_disponible", "mensaje": f"El motor no está disponible: {exc}."},
        )

    @app.exception_handler(RequestValidationError)
    async def entrada_invalida(_request: Request, exc: RequestValidationError) -> JSONResponse:
        campos = [
            {
                "campo": ".".join(str(parte) for parte in error["loc"][1:]) or "cuerpo",
                "problema": error["msg"],
            }
            for error in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content={
                "codigo": "entrada_invalida",
                "mensaje": "La petición no cumple el formato esperado.",
                "campos": campos,
            },
        )

    @app.exception_handler(HTTPException)
    async def error_http(_request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "codigo": CODIGOS.get(exc.status_code, f"http_{exc.status_code}"),
                "mensaje": str(exc.detail),
            },
            headers=exc.headers,
        )

    @app.exception_handler(Exception)
    async def error_interno(_request: Request, exc: Exception) -> JSONResponse:
        traza = traceback.extract_tb(exc.__traceback__)
        if traza:
            origen = traza[-1]
            logger.error("Error interno %s en %s:%s", type(exc).__name__, origen.name, origen.lineno)
        else:
            logger.error("Error interno de tipo %s", type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content={"codigo": "error_interno", "mensaje": "Ocurrió un error inesperado."},
        )
