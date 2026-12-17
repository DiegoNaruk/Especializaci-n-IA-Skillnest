import tempfile
import unittest
from pathlib import Path

from verificar_ficha_completa import verificar_criterios_y_plan, verificar_revision
from variante_ficha import RUTA


class VerificacionCompletaTest(unittest.TestCase):
    def test_plan_detecta_exceso_y_referencias_inexistentes(self):
        texto = RUTA.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "ficha.md"
            ruta.write_text(texto, encoding="utf-8")
            errores, avisos = verificar_criterios_y_plan(texto, ruta)
            self.assertTrue(any("16 h" in error and "tope es 0 h" in error for error in errores))
            self.assertEqual(avisos, [])

            texto = texto.replace("Horas disponibles: 0 h", "Horas disponibles: 20 h")
            texto = texto.replace("CA-03 (RF-02)", "CA-03 (RF-99)")
            ruta.write_text(texto, encoding="utf-8")
            errores, _ = verificar_criterios_y_plan(texto, ruta)
            self.assertTrue(any("RF-99" in error and "no existe" in error for error in errores))
            self.assertFalse(any("los hitos suman" in error for error in errores))

    def test_revision_exige_decisiones_asociadas(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "revision.md"
            ruta.write_text(
                "Revisor: Persona de prueba\nFecha: 2026-01-01\n"
                "- Hallazgo 1: Falta un dato.\n"
                "  Decisión: aceptado. Se agrega el dato.\n"
                "- Hallazgo 2: El plazo no es claro.\n"
                "  Decisión: aplazado. Se revisara despues.\n",
                encoding="utf-8",
            )
            self.assertEqual(verificar_revision(ruta), [])
            texto = ruta.read_text(encoding="utf-8").replace("  Decisión: aplazado", " Decisión: aplazado")
            ruta.write_text(texto, encoding="utf-8")
            self.assertTrue(any("Decisión" in error for error in verificar_revision(ruta)))


if __name__ == "__main__":
    unittest.main()
