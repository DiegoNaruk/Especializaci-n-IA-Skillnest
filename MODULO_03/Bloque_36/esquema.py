from pydantic import BaseModel, ConfigDict, Field


class ConsultaFlete(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description=(
            "Consulta del cliente o despachador sobre tarifas, cobertura, "
            "peajes o reglas de carga (3 a 500 caracteres)."
        ),
        examples=["Cual es el recargo por peaje o carga fragil en Talagante?"],
    )


class RespuestaFlete(BaseModel):
    respuesta: str = Field(
        description="Respuesta generada con base documental o normativa de Friendly Flete."
    )
    fuentes: list[str] = Field(
        description="Documentos operativos que respaldan la respuesta; vacia si no hay."
    )


class EstadoDespacho(BaseModel):
    flete_id: str = Field(
        description="Identificador del servicio de flete (ej. FLT-1001)."
    )
    estado: str = Field(
        description="Estado operativo actual del despacho en ruta o entrega."
    )


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla de validacion.")
    problema: str = Field(description="Regla o restriccion que incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Codigo estable del error (ej. FLETE_NO_ENCONTRADO).")
    mensaje: str = Field(description="Explicacion legible del error para el cliente.")
    campos: list[CampoInvalido] | None = Field(
        default=None,
        description="Detalle por campo cuando falla la validacion de entrada.",
    )