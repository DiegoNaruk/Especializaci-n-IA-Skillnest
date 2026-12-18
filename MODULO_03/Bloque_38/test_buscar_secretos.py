from pathlib import Path

import buscar_secretos


def test_detecta_valor_sin_imprimirlo():
    valor = "valor-simulado"
    linea = "SERVICIO_" + "TOKEN" + " = " + repr(valor)
    hallazgos = buscar_secretos.buscar_en_texto(linea, Path("codigo.py"))
    assert hallazgos == ["codigo.py:1"]
    assert valor not in str(hallazgos)


def test_no_marca_lectura_de_entorno_como_valor():
    linea = 'MODELO_' + 'KEY = os.environ.get("MODELO_KEY")'
    assert buscar_secretos.buscar_en_texto(linea, Path("config.py")) == []


def test_ignora_referencia_compose_pero_no_un_valor_literal():
    nombre = "MODELO_" + "TOKEN"
    referencia = nombre + ": ${MODELO_TOKEN:-}"
    literal = nombre + ": valor-simulado"
    assert buscar_secretos.buscar_en_texto(referencia, Path("compose.yaml")) == []
    assert buscar_secretos.buscar_en_texto(literal, Path("compose.yaml")) == ["compose.yaml:1"]
