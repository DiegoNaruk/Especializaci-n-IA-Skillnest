from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(title="Asistente Friendly Flete", version="0.1.0")


class ConsultaRequest(BaseModel):
    pregunta: str = Field(..., min_length=3, description="Consulta operativa o de soporte")
    servicio: str = Field(default="flete", pattern="^(flete|grua)$")
    comuna: str | None = Field(default=None, description="Comuna de origen o destino")


SERVICIOS_SIMULADOS = {
    "FLT-1001": {
        "servicio": "flete",
        "ruta": "Talagante -> San Bernardo",
        "estado": "en_ruta_con_pin_pendiente",
        "fuente": "despachos_piloto.json",
    },
    "GRU-2004": {
        "servicio": "grua",
        "ruta": "Isla de Maipo -> Talagante",
        "estado": "asignada",
        "fuente": "despachos_piloto.json",
    },
}


@app.post("/consultas")
def consultar(datos: ConsultaRequest):
    texto = datos.pregunta.lower()

    if any(k in texto for k in ("pin", "escrow", "pago", "liber")):
        return {
            "respuesta": (
                "El pago en escrow se libera solo cuando el destinatario confirma "
                "la entrega mediante el PIN de 6 dígitos en WhatsApp."
            ),
            "fuentes": ["politica_escrow_friendly_flete.md"],
        }

    if any(k in texto for k in ("tarifa", "bencina", "combustible", "cne", "km")):
        comuna = datos.comuna or "Talagante / San Bernardo"
        return {
            "respuesta": (
                f"La tarifa base de {datos.servicio} para {comuna} se calcula con "
                "distancia (Mapbox/Distance Matrix), tramo horario y referencia CNE."
            ),
            "fuentes": ["tarifario_cne_piloto.pdf"],
        }

    if any(k in texto for k in ("cobertura", "zona", "comuna", "piloto")):
        return {
            "respuesta": (
                "El piloto inicial opera en Talagante y San Bernardo, con "
                "extensión coordinada desde Isla de Maipo."
            ),
            "fuentes": ["cobertura_piloto.md"],
        }

    for codigo, info in SERVICIOS_SIMULADOS.items():
        if codigo.lower() in texto:
            return {
                "respuesta": (
                    f"Servicio {codigo} ({info['servicio']}, {info['ruta']}): "
                    f"estado '{info['estado']}'."
                ),
                "fuentes": [info["fuente"]],
            }

    return {
        "respuesta": (
            "No encuentro esa información en la base operativa de Friendly Flete."
        ),
        "fuentes": [],
    }


@app.get("/despachos/{codigo}")
def estado_despacho(codigo: str):
    codigo_norm = codigo.upper()
    if codigo_norm not in SERVICIOS_SIMULADOS:
        raise HTTPException(status_code=404, detail="Despacho no encontrado")
    return SERVICIOS_SIMULADOS[codigo_norm]