from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Asistente Friendly Flete", version="0.1.0")


class Consulta(BaseModel):
    pregunta: str


class Respuesta(BaseModel):
    respuesta: str
    fuentes: list[str]


@app.get("/salud")
def salud():
    return {"estado": "ok"}


ENVIO_PEDIDOS = {
    "FLT-1001": "en transito, llega en 2 dias habiles (Talagante -> San Bernardo)",
    "FLT-1002": "entregado con PIN validado",
    "GRU-2001": "asignada, en camino a recoger",
}


@app.get("/envios/{pedido_id}")
def estado_envio(pedido_id: str, detalle: bool = False):
    codigo = pedido_id.upper()
    estado = ENVIO_PEDIDOS.get(codigo, "sin informacion")
    if detalle:
        return {"pedido_id": codigo, "estado": estado, "simulado": True}
    return {"pedido_id": codigo, "estado": estado}


@app.post("/consultas", response_model=Respuesta)
def consultar(consulta: Consulta):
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
