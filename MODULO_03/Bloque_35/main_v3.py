from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Asistente Friendly Flete",
    version="0.1.0",
    description="Responde preguntas sobre tarifas, escrow con PIN, cobertura y despachos de fletes y gruas.",
)


class Consulta(BaseModel):
    pregunta: str = Field(
        description="Pregunta del usuario o transportista, en lenguaje natural.",
        examples=["Como funciona el pago en escrow con PIN?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(description="Texto de la respuesta.")
    fuentes: list[str] = Field(
        description="Documentos operativos que respaldan la respuesta; vacia si no hay."
    )


@app.post(
    "/consultas",
    response_model=Respuesta,
    summary="Consultar la base operativa de Friendly Flete",
    tags=["consultas"],
)
def consultar(consulta: Consulta):
    """Recibe una pregunta y devuelve la respuesta con sus fuentes.

    Si la base operativa no cubre la pregunta, la respuesta lo dice y
    la lista de fuentes va vacia.
    """
    texto = consulta.pregunta.lower()

    if any(k in texto for k in ("pin", "escrow", "pago", "liber")):
        return Respuesta(
            respuesta=(
                "El pago en escrow se libera solo cuando el destinatario confirma "
                "la entrega ingresando el PIN de 6 digitos en WhatsApp."
            ),
            fuentes=["politica_escrow_friendly_flete.md"],
        )

    if any(k in texto for k in ("tarifa", "bencina", "combustible", "cne", "km")):
        return Respuesta(
            respuesta=(
                "La tarifa se calcula segun la distancia de la ruta (Distance Matrix), "
                "el tipo de vehiculo y el precio vigente del combustible informado por la CNE."
            ),
            fuentes=["tarifario_cne_piloto.pdf"],
        )

    if any(k in texto for k in ("cobertura", "zona", "comuna", "piloto")):
        return Respuesta(
            respuesta=(
                "La operacion piloto cubre Talagante y San Bernardo, "
                "con coordinacion desde Isla de Maipo."
            ),
            fuentes=["cobertura_piloto.md"],
        )

    return Respuesta(
        respuesta="No encuentro esa informacion en la base operativa de Friendly Flete.",
        fuentes=[],
    )