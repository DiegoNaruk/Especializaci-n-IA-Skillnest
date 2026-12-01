import json
from google.genai import types

# Dataset de tuning para plataforma de fletes y mudanzas (Friendly Flete)
# Tarea: clasificar mensaje libre de cliente/conductor -> JSON con "intencion" y "prioridad".
ejemplos_raw = [
    (
        "El chofer ya va en camino pero dice que la direccion en Talagante no aparece en el mapa, ayudenme por favor.",
        {"intencion": "incidencia_en_ruta", "prioridad": "alta"},
    ),
    (
        "Necesito cotizar un camion 3/4 para mover unos muebles desde Isla de Maipo hasta San Bernardo el sabado.",
        {"intencion": "cotizacion_flete", "prioridad": "baja"},
    ),
    (
        "Me cobraron el flete en Mercado Pago pero la app marco el viaje como cancelado y no tengo chofer asignado.",
        {"intencion": "pago_o_reembolso", "prioridad": "alta"},
    ),
    (
        "Hola, tienen furgones disponibles hoy por la tarde en Peñaflor para llevar unas cajas?",
        {"intencion": "disponibilidad_vehiculo", "prioridad": "media"},
    ),
    (
        "Quiero cancelar el flete programado para mañana a las 10:00 porque se postergo la entrega.",
        {"intencion": "cancelacion_servicio", "prioridad": "media"},
    ),
    (
        "La camioneta que llego es muy chica para el refrigerador, necesitamos cambiar urgente a un camion 3/4.",
        {"intencion": "cambio_vehiculo", "prioridad": "alta"},
    ),
    (
        "Quisiera saber si el servicio incluye peoneta o ayudante para carga y descarga, sin apuro.",
        {"intencion": "consulta_servicio", "prioridad": "baja"},
    ),
    (
        "La pantalla para confirmar la entrega se queda pegada al subir la foto del comprobante.",
        {"intencion": "falla_tecnica", "prioridad": "media"},
    ),
    (
        "Necesito reprogramar mi flete de las 15:00 para las 17:30 de hoy mismo, ya avise en bodega.",
        {"intencion": "reprogramacion_servicio", "prioridad": "alta"},
    ),
    (
        "Cobran cargo adicional por peajes o estacionamiento dentro de Santiago?",
        {"intencion": "consulta_tarifa", "prioridad": "baja"},
    ),
    (
        "Llevo 25 minutos esperando al furgon en el punto de retiro y no responde los mensajes de WhatsApp.",
        {"intencion": "retraso_conductor", "prioridad": "alta"},
    ),
    (
        "Como puedo inscribir mi camioneta para trabajar haciendo fletes en la zona?",
        {"intencion": "registro_conductor", "prioridad": "baja"},
    ),
]

examples = [
    types.TuningExample(
        text_input=texto,
        output=json.dumps(salida, ensure_ascii=False),
    )
    for texto, salida in ejemplos_raw
]

if __name__ == "__main__":
    print(len(examples), "ejemplos construidos")
    print(examples[0])