from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    consulta: str = Field(
        min_length=3,
        max_length=500,
        description="Solicitud de flete o pregunta en lenguaje natural.",
        examples=["Cotiza un flete de carga liviana desde Talagante a San Bernardo"],
    )


class TarifaDesglosada(BaseModel):
    tarifa_base_clp: int = Field(description="Tarifa base simulada en pesos chilenos.")
    recargos_clp: int = Field(description="Recargos simulados en pesos chilenos.")
    total_clp: int = Field(description="Total estimado simulado en pesos chilenos.")


class Respuesta(BaseModel):
    respuesta: str = Field(description="Respuesta a la solicitud.")
    tarifa_desglosada: TarifaDesglosada | None = Field(
        description="Estimación simulada, o null si no se puede cotizar."
    )
    condiciones: str | None = Field(description="Condiciones de la estimación, si existe.")
    fuentes: list[str] = Field(description="Nombres de los datos simulados consultados.")
    modelo_activo: Literal["simulado", "respaldo", "real"] | None = Field(
        default=None, description="Motor que atendió la consulta; el respaldo usa reglas simuladas."
    )


class EstadoEnvio(BaseModel):
    pedido_id: str = Field(description="Identificador de la orden.")
    estado: str = Field(description="Estado en los datos simulados.")
    simulado: bool = Field(description="Indica que el estado proviene de datos simulados.")


class Salud(BaseModel):
    estado: str = Field(description="Estado de disponibilidad del servicio.")
    entorno: str = Field(description="Entorno de ejecución configurado.")
    modelo: str = Field(description="Indica si existe una clave, sin revelar su valor.")
    modelo_activo: Literal["simulado", "respaldo", "real"] = Field(
        description="Motor seleccionado para las consultas."
    )
    motivo: str | None = Field(default=None, description="Razón por la que se usa el respaldo.")


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla de validación.")
    problema: str = Field(description="Descripción de la regla incumplida.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Descripción del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Errores por campo, cuando corresponda."
    )
