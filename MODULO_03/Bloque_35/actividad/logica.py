from typing import Any

POLITICAS_FLETE = [
    {
        "fuente": "tarifario_friendly_flete.md",
        "palabras": ("tarifa", "base", "cobro", "precio", "cne"),
        "texto": (
            "La tarifa base urbana considera tramo inicial, factor CNE de combustible "
            "y validacion previa por distancia."
        ),
    },
    {
        "fuente": "politicas_operacion_rm.pdf",
        "palabras": ("cobertura", "talagante", "san bernardo", "zona", "peaje"),
        "texto": (
            "El piloto cubre Talagante y San Bernardo; peajes y desvíos se informan "
            "antes de confirmar el despacho."
        ),
    },
    {
        "fuente": "protocolo_entrega_pin.md",
        "palabras": ("pin", "escrow", "entrega", "pago", "fragil"),
        "texto": (
            "La liberacion del pago requiere validacion de PIN en destino y registro "
            "fotografico si el flete incluye carga fragil."
        ),
    },
]

DESPACHOS = {
    "FLT-1001": "en ruta hacia San Bernardo, ETA 35 minutos",
    "FLT-1002": "entregado con PIN validado en Talagante",
}

_cadena_rag: Any = None


def _obtener_cadena_rag():
    """Construye la cadena RAG solo en el primer uso para no exigir API keys al arrancar."""
    global _cadena_rag
    if _cadena_rag is None:
        # Conecta aquí tu constructor del Módulo 2 cuando integres Supabase/Gemini:
        # _cadena_rag = construir_cadena_friendly_flete()
        _cadena_rag = None
    return _cadena_rag


def responder_consulta(pregunta: str) -> tuple[str, list[str]]:
    """Devuelve (respuesta, fuentes). Usa RAG si está configurado; si no, fallback local."""
    cadena = _obtener_cadena_rag()
    if cadena is not None:
        resultado = cadena.invoke(pregunta)
        return resultado["respuesta"], resultado["fuentes"]

    texto = pregunta.lower()
    for regla in POLITICAS_FLETE:
        if any(palabra in texto for palabra in regla["palabras"]):
            return regla["texto"], [regla["fuente"]]
    return "No encuentro esa politica en la base operativa de Friendly Flete.", []


def estado_despacho(flete_id: str) -> str:
    """Estado provisional del flete (en Bloque 36 se reemplazará por 404 si no existe)."""
    return DESPACHOS.get(flete_id, "sin informacion")