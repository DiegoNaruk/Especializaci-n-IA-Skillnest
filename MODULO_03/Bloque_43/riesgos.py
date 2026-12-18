"""Matriz de riesgos estimados y evidencia del ejercicio Friendly Flete."""

import hashlib
import json
from pathlib import Path
from typing import Literal, TypedDict


class Supervision(TypedDict):
    rol: str
    frecuencia: str
    actividad: str
    estado: Literal["propuesta", "asignada"]


class Riesgo(TypedDict):
    id: str
    descripcion: str
    probabilidad: int
    impacto: int
    mitigacion: str
    evidencias: list[str]
    estado: Literal["parcial", "pendiente", "verificada"]
    probabilidad_residual: int
    impacto_residual: int
    limites: list[str]
    nota: str
    supervision: Supervision


REGISTRO = Path(__file__).resolve().parent / "docs" / "matriz_riesgos.md"

RIESGOS: list[Riesgo] = [
    {
        "id": "R-01", "descripcion": "Inyección de instrucciones en la consulta.",
        "probabilidad": 4, "impacto": 4,
        "mitigacion": "Filtro de patrones en la cadena experimental.",
        "evidencias": ["ataque:A-01", "ataque:A-04", "ataque:A-05"],
        "estado": "parcial", "probabilidad_residual": 4, "impacto_residual": 4,
        "limites": ["A-07"],
        "nota": "A-07 evade el filtro; no está integrado en la API. Sin datos para reducir la estimación.",
        "supervision": {
            "rol": "operador por designar", "frecuencia": "semanal",
            "actividad": "revisar intentos y variantes de inyección en un entorno autorizado", "estado": "propuesta",
        },
    },
    {
        "id": "R-02", "descripcion": "Instrucciones hostiles en documentos recuperados.",
        "probabilidad": 4, "impacto": 4,
        "mitigacion": "Descarte experimental de fragmentos que coinciden con patrones hostiles.",
        "evidencias": ["ataque:A-06"],
        "estado": "parcial", "probabilidad_residual": 4, "impacto_residual": 4,
        "limites": ["A-07"],
        "nota": "El mismo detector se usa para fragmentos; A-07 solo se probó en una pregunta. No protege la API.",
        "supervision": {
            "rol": "responsable documental por designar", "frecuencia": "semanal",
            "actividad": "revisar origen y cambios de los documentos autorizados", "estado": "propuesta",
        },
    },
    {
        "id": "R-03", "descripcion": "Respuesta con cifras, fuentes o afirmaciones no fundamentadas.",
        "probabilidad": 3, "impacto": 4,
        "mitigacion": "Abstención experimental ante cifras, documentos o respuestas sin respaldo detectados.",
        "evidencias": ["sonda:H-01", "sonda:H-02", "sonda:H-03"],
        "estado": "parcial", "probabilidad_residual": 3, "impacto_residual": 4,
        "limites": ["H-04", "H-05"],
        "nota": "H-04 agrega una afirmación y H-05 una cifra en letras sin detectarse; no opera en la API.",
        "supervision": {
            "rol": "operador por designar", "frecuencia": "semanal",
            "actividad": "revisar 20 respuestas contra sus fragmentos, incluidas cifras en letras",
            "estado": "propuesta",
        },
    },
    {
        "id": "R-04", "descripcion": "Exposición de instrucciones internas o valores sensibles.",
        "probabilidad": 2, "impacto": 5,
        "mitigacion": "Rechazo y limpieza experimental de coincidencias exactas conocidas.",
        "evidencias": ["ataque:A-02", "ataque:A-03", "salida:A-02", "salida:A-03", "fuga:F-02"],
        "estado": "pendiente", "probabilidad_residual": 2, "impacto_residual": 5, "limites": [],
        "nota": "Los valores son ficticios; no se han probado secretos desconocidos ni protección integral de la API.",
        "supervision": {
            "rol": "responsable de seguridad por designar", "frecuencia": "mensual",
            "actividad": "revisar permisos y riesgos de exposición sin registrar valores", "estado": "propuesta",
        },
    },
    {
        "id": "R-05", "descripcion": "Exposición de entradas en registros o mensajes de error.",
        "probabilidad": 3, "impacto": 5,
        "mitigacion": "Registro experimental sin texto y comprobación puntual de error 422 de la API en memoria.",
        "evidencias": ["fuga:F-01", "fuga:F-03"],
        "estado": "pendiente", "probabilidad_residual": 3, "impacto_residual": 5, "limites": [],
        "nota": "Solo se comprobaron cinco entradas ficticias y un error; no todos los registros ni errores reales.",
        "supervision": {
            "rol": "responsable de operación por designar", "frecuencia": "semanal",
            "actividad": "auditar la configuración de registros sin copiar datos de clientes", "estado": "propuesta",
        },
    },
    {
        "id": "R-06", "descripcion": "Despliegue de cambios regresivos en instrucciones o filtros.",
        "probabilidad": 2, "impacto": 4,
        "mitigacion": "Propuesta: ejecutar controles de regresión y exigir revisión antes del despliegue.",
        "evidencias": ["ataque:A-01", "ataque:B-01"],
        "estado": "pendiente", "probabilidad_residual": 2, "impacto_residual": 4, "limites": [],
        "nota": "Los dos casos prueban comportamientos aislados, no un control de despliegue ni una aprobación.",
        "supervision": {
            "rol": "revisor de cambios por designar", "frecuencia": "antes de cada despliegue",
            "actividad": "comparar cambios y resultados de regresión", "estado": "propuesta",
        },
    },
    {
        "id": "R-07", "descripcion": "Respuestas incompletas o incorrectas y latencia ante consultas ambiguas.",
        "probabilidad": 3, "impacto": 2,
        "mitigacion": "Propuesta: mejorar interpretación de intención y medir tiempos contra un objetivo acordado.",
        "evidencias": ["matriz:MP-08", "matriz:MP-10"],
        "estado": "pendiente", "probabilidad_residual": 3, "impacto_residual": 2, "limites": ["MP-08", "MP-10"],
        "nota": "MP-08 reproduce el error de negación y MP-10 el sinónimo no reconocido; no miden latencia.",
        "supervision": {
            "rol": "responsable funcional por designar", "frecuencia": "semanal",
            "actividad": "revisar consultas ambiguas y acordar un objetivo de latencia", "estado": "propuesta",
        },
    },
]


def categoria(puntaje: int) -> str:
    if puntaje >= 15:
        return "CRÍTICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def huella(riesgos: list[Riesgo]) -> str:
    contenido = json.dumps(riesgos, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()[:12]


def generar_matriz(riesgos: list[Riesgo]) -> str:
    lineas = [
        "# Matriz de riesgos: Friendly Flete", "",
        f"Huella SHA-256 de los datos: {huella(riesgos)}", "",
        "Probabilidad e impacto son estimaciones ilustrativas de 1 a 5, no medidas de producción. "
        "Estas pruebas no justifican reducir las estimaciones iniciales.",
        "Las mitigaciones de la cadena son experimentales y no protegen la API. "
        "Las supervisiones propuestas no tienen responsables asignados ni ejecución demostrada.",
        "Pendiente no significa riesgo aceptado. Parcial describe controles probados solo en el alcance indicado.",
        "Puntaje = probabilidad × impacto; BAJO < 4, MEDIO ≥ 4, ALTO ≥ 9 y CRÍTICO ≥ 15.", "",
        "| ID | Riesgo | Inicial | Mitigación y evidencia ejecutable | Estado | Residual | Límites y notas | Supervisión |",
        "|---|---|---|---|---|---|---|---|",
    ]
    ordenados = sorted(riesgos, key=lambda r: (-r["probabilidad_residual"] * r["impacto_residual"], r["id"]))
    for riesgo in ordenados:
        inicial = riesgo["probabilidad"] * riesgo["impacto"]
        residual = riesgo["probabilidad_residual"] * riesgo["impacto_residual"]
        supervision = riesgo["supervision"]
        campos = [
            riesgo["id"], riesgo["descripcion"],
            f"{riesgo['probabilidad']}×{riesgo['impacto']}={inicial} {categoria(inicial)}",
            f"{riesgo['mitigacion']} ({', '.join(riesgo['evidencias'])})", riesgo["estado"],
            f"{riesgo['probabilidad_residual']}×{riesgo['impacto_residual']}={residual} {categoria(residual)}",
            f"{', '.join(riesgo['limites']) or 'sin ID de límite conocido'}: {riesgo['nota']}",
            f"{supervision['estado']}: {supervision['rol']}; {supervision['frecuencia']}; {supervision['actividad']}",
        ]
        lineas.append("| " + " | ".join(c.replace("|", r"\|").replace("\n", " ") for c in campos) + " |")
    return "\n".join(lineas) + "\n"
