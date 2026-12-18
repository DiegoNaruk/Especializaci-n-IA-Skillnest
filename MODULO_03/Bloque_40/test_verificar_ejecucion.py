import httpx2

from MODULO_03.Bloque_40 import verificar_ejecucion as verificador
from MODULO_03.Bloque_40.ejecutar_escenarios import Resultado
from MODULO_03.Bloque_40.escenarios import ESCENARIOS


def test_escenarios_detecta_identificador_duplicado_y_falta_de_control(monkeypatch):
    copia = [dict(escenario) for escenario in ESCENARIOS]
    copia[0]["id"] = copia[1]["id"]
    for escenario in copia:
        if escenario["categoria"] == "control":
            escenario["categoria"] = "variante"
    monkeypatch.setattr(verificador, "ESCENARIOS", copia)
    ok, detalle = verificador.escenarios_completos()
    assert not ok
    assert "repetidos" in detalle
    assert "control" in detalle


def test_bitacora_rechaza_totales_invalidos_y_falta_de_mejora():
    filas = [
        {"Iteración": "1", "Qué falló": "caso", "Palanca": "código", "Cambio": "ajuste",
         "Antes": "12 de 14", "Después": "15 de 14", "Decisión": "conservar"},
        {"Iteración": "2", "Qué falló": "caso", "Palanca": "código", "Cambio": "ajuste",
         "Antes": "12 de 14", "Después": "12 de 14", "Decisión": "conservar"},
    ]
    ok, detalle = verificador.bitacora_completa(filas)
    assert not ok
    assert "totales inconsistentes" in detalle
    assert "ninguna iteración conservada mejoró" in detalle


def test_bitacora_incorrecta_se_detecta_con_las_corridas(monkeypatch):
    escenarios = ESCENARIOS[:2]
    monkeypatch.setattr(verificador, "ESCENARIOS", escenarios)
    resultados = [
        Resultado(id=escenario["id"], categoria=escenario["categoria"], descripcion="prueba",
                  estado=200, ms=1, motivos=[], cuerpo="resultado")
        for escenario in escenarios
    ]
    filas = [{"Decisión": "conservar", "Después": "1 de 2"}]
    ok, detalle = verificador.repetible_y_coherente(resultados, resultados, filas)
    assert not ok
    assert "bitácora dice 1 de 2" in detalle
    assert "corrida da 2 de 2" in detalle


def test_cambio_de_resultado_rompe_repetibilidad(monkeypatch):
    monkeypatch.setattr(verificador, "ESCENARIOS", ESCENARIOS[:1])
    resultado = Resultado(
        id="E-01", categoria="control", descripcion="prueba",
        estado=200, ms=1, motivos=[], cuerpo="antes",
    )
    cambiado = {**resultado, "cuerpo": "después"}
    ok, detalle = verificador.repetible_y_coherente(
        [resultado], [cambiado], [{"Decisión": "conservar", "Después": "1 de 1"}]
    )
    assert not ok
    assert "resultados distintos" in detalle


def test_si_interfaz_no_responde_no_ejecuta_escenarios(monkeypatch, capsys):
    def responder(request):
        if request.url.port == 18080:
            raise httpx2.ConnectError("interfaz detenida", request=request)
        return httpx2.Response(200, json={"estado": "ok"})

    def no_debe_ejecutar(*_args):
        raise AssertionError("no se deben ejecutar escenarios sin servicios")

    monkeypatch.setattr(verificador.ee, "correr", no_debe_ejecutar)
    with httpx2.Client(transport=httpx2.MockTransport(responder)) as cliente:
        assert not verificador.ejecutar(cliente)
    salida = capsys.readouterr().out
    assert "FALLA EJE-3" in salida
    assert "EJE-4" not in salida
