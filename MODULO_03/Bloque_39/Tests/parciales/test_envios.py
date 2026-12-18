from MODULO_03.Bloque_38.servicio import logica


def test_pedido_conocido_devuelve_estado(monkeypatch):
    monkeypatch.setattr(logica, "PEDIDOS", {"FF-001": "pendiente"})
    envio = logica.estado_envio("FF-001")
    assert envio is not None
    assert envio.pedido_id == "FF-001"
    assert envio.estado == "pendiente"
    assert envio.simulado is True


def test_pedido_inexistente_devuelve_none(monkeypatch):
    monkeypatch.setattr(logica, "PEDIDOS", {"FF-001": "pendiente"})
    assert logica.estado_envio("FF-999") is None


def test_identificador_en_minusculas_se_normaliza(monkeypatch):
    monkeypatch.setattr(logica, "PEDIDOS", {"FF-001": "pendiente"})
    assert logica.estado_envio("ff-001") == logica.estado_envio("FF-001")


def test_contrato_estado_o_ausencia(monkeypatch):
    monkeypatch.setattr(logica, "PEDIDOS", {"FF-001": "pendiente"})
    for pedido in ("FF-001", "FF-999"):
        envio = logica.estado_envio(pedido)
        if envio is not None:
            datos = envio.model_dump()
            assert set(datos) == {"pedido_id", "estado", "simulado"}
            assert isinstance(datos["pedido_id"], str)
            assert isinstance(datos["estado"], str)
            assert isinstance(datos["simulado"], bool)
