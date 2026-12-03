from collections.abc import Mapping
from math import isclose, isfinite


PESOS = {
    "pipeline_funcional": 0.25,
    "recuperacion_citacion": 0.15,
    "costo_latencia": 0.10,
    "personalizacion": 0.15,
    "observabilidad": 0.15,
    "seguridad_gobernanza": 0.20,
}

UMBRAL_APROBACION = 80


def _validar_pesos(pesos: Mapping[str, float]) -> None:
    if not pesos:
        raise ValueError("La rúbrica debe incluir al menos un criterio.")

    for criterio, peso in pesos.items():
        if isinstance(peso, bool) or not isinstance(peso, (int, float)):
            raise ValueError(f"El peso de {criterio!r} debe ser numérico.")
        if not isfinite(peso) or peso < 0:
            raise ValueError(f"El peso de {criterio!r} debe ser finito y no negativo.")

    if not isclose(sum(pesos.values()), 1.0, rel_tol=0.0, abs_tol=1e-9):
        raise ValueError("Los pesos de la rúbrica deben sumar 1.0.")


def promedio_ponderado(
    puntajes: Mapping[str, float],
    pesos: Mapping[str, float] = PESOS,
) -> float:
    """Calcula el promedio de seis dimensiones puntuadas entre 0 y 100."""
    _validar_pesos(pesos)

    if set(puntajes) != set(pesos):
        faltantes = sorted(set(pesos) - set(puntajes))
        desconocidos = sorted(set(puntajes) - set(pesos))
        raise ValueError(
            f"Los criterios no coinciden; faltantes={faltantes}, "
            f"desconocidos={desconocidos}."
        )

    for criterio, puntaje in puntajes.items():
        if isinstance(puntaje, bool) or not isinstance(puntaje, (int, float)):
            raise ValueError(f"El puntaje de {criterio!r} debe ser numérico.")
        if not isfinite(puntaje) or not 0 <= puntaje <= 100:
            raise ValueError(f"El puntaje de {criterio!r} debe estar entre 0 y 100.")

    return sum(puntajes[criterio] * pesos[criterio] for criterio in pesos)


def evaluar_gate(
    puntajes: Mapping[str, float],
    no_compensables_ok: bool,
    umbral: float = UMBRAL_APROBACION,
) -> tuple[float, bool]:
    """Aprueba solo si se alcanza el umbral y pasan todos los criterios críticos."""
    if not isinstance(no_compensables_ok, bool):
        raise ValueError("no_compensables_ok debe ser True o False.")
    if isinstance(umbral, bool) or not isinstance(umbral, (int, float)):
        raise ValueError("El umbral debe ser numérico.")
    if not isfinite(umbral) or not 0 <= umbral <= 100:
        raise ValueError("El umbral debe estar entre 0 y 100.")

    promedio = promedio_ponderado(puntajes)
    return promedio, promedio >= umbral and no_compensables_ok


def main() -> None:
    puntajes = {
        "pipeline_funcional": 95,
        "recuperacion_citacion": 90,
        "costo_latencia": 85,
        "personalizacion": 88,
        "observabilidad": 92,
        "seguridad_gobernanza": 80,
    }

    print("suma de pesos:", sum(PESOS.values()))

    promedio_1, aprueba_1 = evaluar_gate(puntajes, no_compensables_ok=False)
    print(
        f"caso 1: promedio {promedio_1:.1f}, "
        f"no compensables OK? False -> aprueba? {aprueba_1}"
    )

    promedio_2, aprueba_2 = evaluar_gate(puntajes, no_compensables_ok=True)
    print(
        f"caso 2: promedio {promedio_2:.1f}, "
        f"no compensables OK? True -> aprueba? {aprueba_2}"
    )

    puntajes_bajos = {criterio: valor - 15 for criterio, valor in puntajes.items()}
    promedio_3, aprueba_3 = evaluar_gate(
        puntajes_bajos,
        no_compensables_ok=True,
    )
    print(
        f"caso 3: promedio {promedio_3:.1f}, "
        f"no compensables OK? True -> aprueba? {aprueba_3}"
    )


if __name__ == "__main__":
    main()