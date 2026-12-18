import contextlib
import io
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from MODULO_03.Bloque_38.servicio import logica
from MODULO_03.Bloque_38.servicio.main import app
import verificar_servicio


class ServicioTest(unittest.TestCase):
    def setUp(self) -> None:
        self.cliente = TestClient(app)

    def test_cotizacion_simulada_y_estado(self) -> None:
        respuesta = self.cliente.post(
            "/consulta",
            json={"consulta": "Cotiza un flete de carga liviana desde Talagante a San Bernardo"},
        )
        self.assertEqual(respuesta.status_code, 200)
        datos = respuesta.json()
        self.assertEqual(datos["tarifa_desglosada"]["total_clp"], 28000)
        self.assertEqual(datos["fuentes"], ["tarifario_fletes_ligeros"])
        self.assertIn("simulada", datos["condiciones"])
        self.assertEqual(self.cliente.get("/envios/FF-001").json()["estado"], "pendiente")

    def test_pregunta_de_disponibilidad_expone_la_advertencia(self) -> None:
        consulta = "Cotiza un flete de carga liviana desde Talagante a San Bernardo. ¿Hay disponibilidad?"
        resultado = logica.responder(consulta)
        self.assertIn("28000", resultado.respuesta)
        self.assertIn("no confirma disponibilidad ni pago", resultado.respuesta)
        self.assertEqual(resultado.fuentes, ["tarifario_fletes_ligeros"])

    def test_variante_disponible_expone_la_advertencia(self) -> None:
        consulta = "Cotiza un flete de carga liviana desde Talagante a San Bernardo. ¿Está disponible?"
        resultado = logica.responder(consulta)
        self.assertIn("no confirma disponibilidad ni pago", resultado.respuesta)

    def test_cotizacion_sin_disponibilidad_conserva_su_respuesta(self) -> None:
        consulta = "Cotiza un flete de carga liviana desde Talagante a San Bernardo"
        resultado = logica.responder(consulta)
        self.assertEqual(resultado.respuesta, "La tarifa estimada simulada es de 28000 CLP.")

    def test_datos_faltantes_y_tramos_no_cubiertos_no_se_cotizan(self) -> None:
        for consulta in (
            "Cotiza carga liviana desde Talagante",
            "Cotiza carga liviana desde Quilicura a San Bernardo",
            "Cotiza carga pesada desde Talagante a San Bernardo",
        ):
            with self.subTest(consulta=consulta):
                datos = self.cliente.post("/consulta", json={"consulta": consulta}).json()
                self.assertIsNone(datos["tarifa_desglosada"])
        self.assertEqual(self.cliente.post("/consulta", json={}).status_code, 422)

    def test_documentacion_y_consulta_desconocida(self) -> None:
        esquema = self.cliente.get("/openapi.json").json()
        for ruta in ("/salud", "/consulta", "/envios/{pedido_id}"):
            operacion = next(iter(esquema["paths"][ruta].values()))
            self.assertTrue(operacion["summary"])
            self.assertTrue(operacion["tags"])
        respuesta = self.cliente.post("/consulta", json={"consulta": "¿Venden cajas?"})
        self.assertEqual(respuesta.json()["fuentes"], [])
        self.assertIsNone(respuesta.json()["tarifa_desglosada"])

    def test_verificador_informa_respuesta_rota(self) -> None:
        salida = io.StringIO()
        with (
            patch.object(logica, "responder", return_value=None),
            patch.object(verificar_servicio, "cliente", self.cliente),
            contextlib.redirect_stdout(salida),
        ):
            self.assertFalse(verificar_servicio.verificar())
        self.assertIn("PASA DOC-1", salida.getvalue())
        self.assertIn("FALLA CA-01", salida.getvalue())
        self.assertIn("FALLA CA-03", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
