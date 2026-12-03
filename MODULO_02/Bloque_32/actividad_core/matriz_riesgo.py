def puntaje_riesgo(probabilidad, impacto):
    return probabilidad * impacto


def categoria_riesgo(puntaje):
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad, impacto):
    categoria_actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [
        (probabilidad + 1, impacto),
        (probabilidad - 1, impacto),
        (probabilidad, impacto + 1),
        (probabilidad, impacto - 1),
    ]
    for p2, i2 in vecinos:
        if not (1 <= p2 <= 5 and 1 <= i2 <= 5):
            continue
        if categoria_riesgo(puntaje_riesgo(p2, i2)) != categoria_actual:
            return True
    return False


mis_riesgos = [
    {
        "riesgo": "Inyeccion de prompt via documentos o notas externas indexadas en el RAG",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Sanitizacion y delimitacion de contexto no confiable (Bloque 31)",
    },
    {
        "riesgo": "Respuesta con datos o reglas inventadas cuando el recuperador devuelve fragmentos poco relevantes",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "Instruccion estricta de anclaje al contexto y validacion de respuestas (Bloque 31)",
    },
    {
        "riesgo": "Filtracion de informacion sensible o parametros internos por falta de aislamiento de contexto",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Reglas de denegacion y control de permisos por fuente recuperada",
    },
    {
        "riesgo": "Despliegue accidental de un prompt regresivo sin revision previa",
        "probabilidad": 2,
        "impacto": 4,
        "mitigacion": "Versionado con huella SHA-256 y aprobacion humana con interrupt en LangGraph (Bloque 32)",
    },
    {
        "riesgo": "Aumento de latencia o respuestas incompletas ante consultas ambiguas en el flujo",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Reescritura acotada de consulta y limites de recuperacion en el grafo",
    },
]

for r in mis_riesgos:
    r["puntaje"] = puntaje_riesgo(r["probabilidad"], r["impacto"])
    r["categoria"] = categoria_riesgo(r["puntaje"])
    r["al_limite"] = esta_en_el_limite(r["probabilidad"], r["impacto"])

print("=== MATRIZ ORDENADA POR PUNTAJE ===")
for r in sorted(mis_riesgos, key=lambda x: -x["puntaje"]):
    marca = "[AL LIMITE]" if r["al_limite"] else "[ESTABLE]  "
    print(
        f"{r['categoria']:8} ({r['puntaje']:2}) {marca} - {r['riesgo']} "
        f"| Mitigacion: {r['mitigacion']}"
    )

print("\n=== CANDIDATOS A REVISION HUMANA (AL LIMITE) ===")
for r in mis_riesgos:
    if r["al_limite"]:
        print("revisar con otra persona:", r["riesgo"])
