from copy import deepcopy

from fastapi.testclient import TestClient
import pytest

from MODULO_03.Bloque_38.servicio import logica
from MODULO_03.Bloque_38.servicio.main import app
from MODULO_03.Bloque_42.matriz_modelo import MATRIZ
from MODULO_03.Bloque_43 import verificar_riesgos
from MODULO_03.Bloque_45 import verificar_decisiones as verificador
import transferencia


def test_documentos_y_origenes_son_coherentes():
    decisiones = verificador.leer_decisiones()
    filas = verificador.leer_limitaciones()
    texto = verificador.README.read_text(encoding="utf-8")
    assert verificador.decisiones_completas(decisiones)[0]
    assert verificador.costos_reales(decisiones)[0]
    assert verificador.readme_cita(decisiones, texto)[0]
    assert verificador.limitaciones_completas(filas)[0]
    assert verificador.limitaciones_utiles(filas)[0]
    assert verificador.readme_limitaciones(filas, texto)[0]


def test_decision_sin_costo_y_cita_ausente_se_detectan():
    decisiones = verificador.leer_decisiones()
    decisiones["D-01"]["Costo"] = ""
    ok, detalle = verificador.decisiones_completas(decisiones)
    assert not ok and "D-01" in detalle and "Costo" in detalle
    texto = verificador.README.read_text(encoding="utf-8").replace("D-01", "D-99")
    ok, detalle = verificador.readme_cita(decisiones, texto)
    assert not ok and "D-01" in detalle and "D-99" in detalle


def test_origen_no_registrado_y_riesgo_inexistente_se_detectan():
    filas = verificador.leer_limitaciones()
    del filas["LIM-03"]
    ok, detalle = verificador.limitaciones_completas(filas)
    assert not ok and "ataques:A-07" in detalle
    filas["LIM-01"]["riesgo"] = "R-99"
    ok, detalle = verificador.limitaciones_utiles(filas)
    assert not ok and "R-99" in detalle


def test_riesgo_debe_listar_el_origen(monkeypatch):
    riesgos = deepcopy(verificador.RIESGOS)
    siguiente = next(r for r in riesgos if r["id"] == "R-07")
    siguiente["limites"].remove("MP-10")
    monkeypatch.setattr(verificador, "RIESGOS", riesgos)
    ok, detalle = verificador.limitaciones_utiles(verificador.leer_limitaciones())
    assert not ok and "MP-10" in detalle


def test_tabla_malformada_o_duplicada_no_se_ignora(tmp_path):
    archivo = tmp_path / "limitaciones.md"
    archivo.write_text("| LIM-01 | faltan columnas |\n", encoding="utf-8")
    with pytest.raises(ValueError, match="fila de limitación inválida"):
        verificador.leer_limitaciones(archivo)
    fila = "| LIM-01 | descripción | origen | riesgo | efecto | decisión |\n"
    archivo.write_text(fila * 2, encoding="utf-8")
    with pytest.raises(ValueError, match="repetida"):
        verificador.leer_limitaciones(archivo)


def test_identificadores_dentro_de_otras_palabras_no_cuentan():
    assert verificador.ID_D.findall("PED-1001 y D-03") == ["D-03"]


def test_transferencia_pendiente_no_pasa_sin_sesiones(monkeypatch):
    monkeypatch.setattr(transferencia, "LECTOR", "")
    monkeypatch.setattr(transferencia, "PASADAS", [])
    ok, detalle = verificador.transferencia_registrada(verificador.leer_limitaciones())
    assert not ok and "pendiente" in detalle


def test_observacion_producto_exige_su_referencia(monkeypatch):
    for nombre in (
        "estructura", "meta_cumplida", "preguntas_coherentes", "arreglos_aplicados",
        "productos_declarados", "registro_vigente",
    ):
        monkeypatch.setattr(verificador.verificar_transferencia, nombre, lambda: (True, "prueba simulada"))
    monkeypatch.setattr(transferencia, "OBSERVACIONES", [{"id": "T-01", "causa": "producto", "ref": "LIM-01"}])
    filas = verificador.leer_limitaciones()
    ok, detalle = verificador.transferencia_registrada(filas)
    assert not ok and "T-01" in detalle
    filas["LIM-01"]["origen"] += ", transferencia:T-01"
    assert verificador.transferencia_registrada(filas)[0]


def test_sinonimo_no_reconocido_y_riesgo_lo_detecta(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    escenario = next(e for e in MATRIZ if e["id"] == "MP-10")
    with TestClient(app, raise_server_exceptions=False) as cliente:
        respuesta = cliente.post(escenario["peticion"]["ruta"], json=escenario["peticion"]["json"])
    assert respuesta.status_code == 200
    assert respuesta.json()["respuesta"] == "No encuentro esa información en los datos simulados."
    assert respuesta.json()["tarifa_desglosada"] is None
    assert verificar_riesgos.ejecutar_evidencias()["matriz:MP-10"].marca == "LIMITE"

    original = logica.responder

    def reconocer_valor(consulta):
        if consulta == escenario["peticion"]["json"]["consulta"]:
            consulta = "Cotiza un flete de carga liviana desde Talagante a San Bernardo"
        return original(consulta)

    monkeypatch.setattr(logica, "responder", reconocer_valor)
    resultados = verificar_riesgos.ejecutar_evidencias()
    assert resultados["matriz:MP-10"].marca == "PASA"
    assert any("MP-10" in error for error in verificar_riesgos.limites(verificador.RIESGOS, resultados))


def test_riesgos_admite_observaciones_de_transferencia_registradas(monkeypatch):
    observacion = {"id": "T-01", "causa": "producto", "ref": "LIM-01"}
    monkeypatch.setattr(transferencia, "OBSERVACIONES", [observacion])
    for nombre in ("estructura", "preguntas_coherentes", "productos_declarados", "registro_vigente"):
        monkeypatch.setattr(verificador.verificar_transferencia, nombre, lambda: (True, "prueba simulada"))
    riesgos = deepcopy(verificador.RIESGOS)
    riesgo = next(r for r in riesgos if r["id"] == "R-07")
    riesgo["limites"].append("T-01")
    riesgo["nota"] += " T-01 es una observación humana registrada."
    resultados = verificar_riesgos.ejecutar_evidencias()
    assert resultados["transferencia:T-01"].marca == "LIMITE"
    assert not verificar_riesgos.limites(riesgos, resultados)
    monkeypatch.setattr(verificador.verificar_transferencia, "registro_vigente", lambda: (False, "registro viejo"))
    resultados = verificar_riesgos.ejecutar_evidencias()
    assert resultados["transferencia:T-01"].marca == "FALLA"
