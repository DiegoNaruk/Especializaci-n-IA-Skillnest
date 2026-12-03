import pytest

from exigencia_funcional import PESOS, evaluar_gate, promedio_ponderado


PUNTAJES = {
    "pipeline_funcional": 95,
    "recuperacion_citacion": 90,
    "costo_latencia": 85,
    "personalizacion": 88,
    "observabilidad": 92,
    "seguridad_gobernanza": 80,
}


def test_pesos_suman_uno_y_reproducen_el_ejemplo():
    assert sum(PESOS.values()) == pytest.approx(1.0)
    assert promedio_ponderado(PUNTAJES) == pytest.approx(88.75)


def test_criterio_no_compensable_no_se_puede_compensar_con_el_promedio():
    promedio_falla, aprueba_falla = evaluar_gate(
        PUNTAJES,
        no_compensables_ok=False,
    )
    promedio_aprueba, aprueba_pasa = evaluar_gate(
        PUNTAJES,
        no_compensables_ok=True,
    )

    assert promedio_falla == pytest.approx(88.75)
    assert promedio_aprueba == pytest.approx(promedio_falla)
    assert aprueba_falla is False
    assert aprueba_pasa is True


def test_promedio_bajo_el_umbral_no_aprueba():
    puntajes_bajos = {
        criterio: puntaje - 15 for criterio, puntaje in PUNTAJES.items()
    }

    promedio, aprueba = evaluar_gate(
        puntajes_bajos,
        no_compensables_ok=True,
    )

    assert promedio == pytest.approx(73.75)
    assert aprueba is False


@pytest.mark.parametrize(
    "puntajes",
    [
        {**PUNTAJES, "criterio_desconocido": 50},
        {criterio: puntaje for criterio, puntaje in PUNTAJES.items() if criterio != "observabilidad"},
        {**PUNTAJES, "observabilidad": 101},
    ],
)
def test_rechaza_puntajes_incompletos_desconocidos_o_fuera_de_rango(puntajes):
    with pytest.raises(ValueError):
        promedio_ponderado(puntajes)
