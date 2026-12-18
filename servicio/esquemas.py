from pydantic import BaseModel, Field


class Consulta(BaseModel):
    consulta: str = Field(
        min_length=1,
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


class EstadoEnvio(BaseModel):
    pedido_id: str = Field(description="Identificador de la orden.")
    estado: str = Field(description="Estado en los datos simulados.")
    simulado: bool = Field(description="Indica que el estado proviene de datos simulados.")


class Salud(BaseModel):
    estado: str = Field(description="Estado de disponibilidad del servicio.")
