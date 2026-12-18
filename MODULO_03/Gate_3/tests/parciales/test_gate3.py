from subprocess import CompletedProcess

from MODULO_03.Gate_3 import verificar_gate3 as gate
from MODULO_03.Gate_3.rubrica_gate3 import CRITERIOS, ENTREGABLES, NO_COMPENSABLES


def perfectos():
    return {
        fuente: gate.Evidencia(1, 1, "comprobación")
        for _, _, _, fuentes in CRITERIOS for fuente in fuentes
    }


def test_fuentes_y_entregables_corresponden_al_proyecto():
    assert sum(c[2] for c in CRITERIOS) == 100
    fuentes = {f for _, _, _, fs in CRITERIOS for f in fs}
    assert fuentes == set(gate.FUENTES) | {"stack", "integracion_ia"}
    assert all(f in fuentes for _, _, fs in NO_COMPENSABLES for f in fs)
    assert all((gate.RAIZ / ruta).is_file() for _, rutas in ENTREGABLES for ruta in rutas)


def test_puntaje_refleja_parciales_y_ausencias():
    resultados = perfectos()
    resultados["readme"] = gate.Evidencia(4, 8, "mitad")
    filas = {fila[0]: fila[3] for fila in gate.puntuar(resultados)}
    assert filas["C7"] == 3.75
    del resultados["readme"]
    filas = {fila[0]: fila[3] for fila in gate.puntuar(resultados)}
    assert filas["C7"] == 2.5


def test_un_no_compensable_no_se_compensa_y_lo_humano_no_se_inventa():
    resultados = perfectos()
    resultados["secretos"] = gate.Evidencia(0, 1, "hallazgo")
    estados = gate.estados_no_compensables(resultados)
    assert estados["NC-4"].startswith("falla")
    assert gate.decidir(99, estados, [])[0] == "NO APRUEBA"
    resultados["secretos"] = gate.Evidencia(1, 1, "sin coincidencias")
    estados = gate.estados_no_compensables(resultados)
    assert all(estados[id_].startswith("pendiente") for id_ in ("NC-1", "NC-3", "NC-4"))
    assert gate.decidir(100, estados, [])[0] == "PROVISIONAL"


def test_evidencia_omitida_no_es_exito_ni_rechazo_definitivo():
    estados = gate.estados_no_compensables({})
    assert estados["NC-1"].startswith("pendiente")
    assert gate.decidir(40, estados, ["stack"])[0] == "PROVISIONAL"


def test_interpreta_salida_y_no_ignora_fallos_o_limites():
    assert gate.leer_cifras("6 de 8 reglas verificadas", 1) == (6, 8)
    assert gate.leer_cifras("8 de 8 comprobaciones cumplidas", 1) == (8, 9)
    assert gate.leer_cifras("14 pasan, 3 límite(s), 0 fallan; total 17", 0) == (14, 17)
    assert gate.leer_cifras("2 failed, 10 passed", 1, True) == (10, 12)
    assert gate.leer_cifras("no se encontraron pruebas", 5, True) == (0, 1)


def test_resultado_sin_resumen_no_oculta_codigo_no_cero(monkeypatch):
    monkeypatch.setattr(gate.subprocess, "run", lambda *a, **k: CompletedProcess([], 1, "falló", ""))
    resultado = gate.correr_fuente("readme")
    assert resultado.cumplidas == 0 and resultado.total == 1
    assert "falló" in resultado.detalle
    monkeypatch.setattr(gate.subprocess, "run", lambda *a, **k: CompletedProcess([], 0, "documento vigente", "error simulado"))
    assert gate.correr_fuente("api_md").detalle == "documento vigente"


def test_informe_nombra_los_limites_y_fuentes_pendientes():
    resultados = {"demo": gate.Evidencia(1, 1, "ok")}
    estados = gate.estados_no_compensables(resultados)
    texto = gate.generar_informe(
        resultados, gate.puntuar(resultados), estados, ("PROVISIONAL", "pendiente"), ["frio"],
    )
    assert "frio" in texto and "no es una calificación oficial" in texto
    assert "no integra un modelo real" in texto and "NC-3" in texto


def test_puertos_ocupados_no_intenta_detener_otros_servicios(monkeypatch):
    monkeypatch.setattr(gate, "puertos_libres", lambda: False)
    resultado = gate.fuentes_docker()
    assert resultado["stack"].cumplidas == 0
    assert "ocupados" in resultado["stack"].detalle
