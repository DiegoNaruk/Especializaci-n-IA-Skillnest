"""Rúbrica del Gate 3 y condiciones no compensables propuestas."""

UMBRAL = 60
CRITERIOS = (
    ("C1", "Problema, requerimientos y arquitectura", 10, ("ficha", "decisiones")),
    ("C2", "Funcionamiento end-to-end", 25, ("frio", "demo", "stack", "ejecucion")),
    ("C3", "Integración IA, orquestación y RAG", 15, ("mitigaciones", "integracion_ia")),
    ("C4", "Backend FastAPI y Docker", 15, ("servicio", "api_md", "dockerfile", "compose")),
    ("C5", "QA, pruebas y evaluación de calidad", 10, ("pytest", "matriz", "parciales")),
    ("C6", "Seguridad, riesgos y trazabilidad", 10, ("riesgos", "secretos", "registro")),
    ("C7", "Documentación técnica", 5, ("readme", "transferencia")),
    ("C8", "Demo y defensa técnica", 10, ("guion", "demo", "respaldo")),
)

NO_COMPENSABLES = (
    ("NC-1", "Funcionamiento end-to-end en contenedores", ("demo", "stack", "ejecucion")),
    ("NC-2", "Endpoints funcionales y validados", ("servicio",)),
    ("NC-3", "Demostración en vivo ante el evaluador", ()),
    ("NC-4", "Sin credenciales ni datos reales", ("secretos",)),
)

ENTREGABLES = (
    ("Código y contenedor", ("MODULO_03/Bloque_38/servicio/main.py", "MODULO_03/Bloque_38/Dockerfile", "MODULO_03/Bloque_38/compose.yaml")),
    ("README técnico", ("README.md",)),
    ("Matrices de prueba y riesgo", ("MODULO_03/Bloque_42/docs/matriz_modelo.md", "MODULO_03/Bloque_43/docs/matriz_riesgos.md")),
    ("Demo y respaldo", ("MODULO_03/Gate_3/ensayo_demo.py", "MODULO_03/Gate_3/docs/demo_respaldo.md")),
    ("Presentación ejecutiva", ("MODULO_03/Gate_3/docs/defensa.md", "MODULO_03/Gate_3/docs/presentacion.md")),
)
