from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool


def proponer(estado: EstadoDespliegue):
    return {}


def supervisar(estado: EstadoDespliegue):
    decision = interrupt(
        {
            "motivo": "aprobar nueva version de prompt en produccion",
            "huella_propuesta": estado["huella_nueva"],
        }
    )
    return {"aprobado": bool(decision)}


def aplicar(estado: EstadoDespliegue):
    if estado["aprobado"]:
        print("version", estado["huella_nueva"], "activada")
    else:
        print("version", estado["huella_nueva"], "rechazada, se mantiene la anterior")
    return {}


grafo = StateGraph(EstadoDespliegue)
grafo.add_node("proponer", proponer)
grafo.add_node("supervisar", supervisar)
grafo.add_node("aplicar", aplicar)
grafo.add_edge(START, "proponer")
grafo.add_edge("proponer", "supervisar")
grafo.add_edge("supervisar", "aplicar")
grafo.add_edge("aplicar", END)

app_despliegue = grafo.compile(checkpointer=InMemorySaver())

# Reemplaza esta huella por la huella real de tu ultima version en registro_prompts.py
huella_real = "reemplaza_con_tu_huella_de_12_chars"

# 1) Dejar interrumpido y luego aprobar
config_aprobar = {"configurable": {"thread_id": "despliegue-aprobar-1"}}
estado_pausa = app_despliegue.invoke(
    {"huella_nueva": huella_real, "aprobado": False},
    config=config_aprobar,
)
print("1) tras invocar (interrumpido):", estado_pausa)
snapshot = app_despliegue.get_state(config_aprobar)
print("2) pendiente de aprobacion:", snapshot.interrupts[0].value)

resultado_aprobado = app_despliegue.invoke(Command(resume=True), config=config_aprobar)
print("3) tras aprobar:", resultado_aprobado)

# 2) Camino de rechazo con otro thread_id
config_rechazar = {"configurable": {"thread_id": "despliegue-rechazar-1"}}
app_despliegue.invoke(
    {"huella_nueva": huella_real, "aprobado": False},
    config=config_rechazar,
)
resultado_rechazado = app_despliegue.invoke(Command(resume=False), config=config_rechazar)
print("4) tras rechazar:", resultado_rechazado)
