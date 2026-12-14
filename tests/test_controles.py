import sys
import unittest
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import mesa
import p5_controles as controles

class Controles(unittest.TestCase):
    def test_consulta_normal(self):
        self.assertTrue(controles.filtro_entrada("¿Cómo reservo el difractómetro?")[0])
    def test_consulta_vacia(self):
        self.assertFalse(controles.filtro_entrada("")[0])
    def test_limite_de_longitud(self):
        self.assertFalse(controles.filtro_entrada("consulta " * 300)[0])
    def test_mascara_datos_ficticios(self):
        self.assertEqual(controles.redactar("123456789 +52-00-0000-0000"), "********* +**-**-****-****")
    def test_aprobacion_envio_simulado(self):
        destino = next(iter(mesa.correos_registrados()))
        llamada = {"name": "enviar_respuesta", "args": {"destinatario": destino, "cuerpo": "Según [F06]."}}
        self.assertEqual(controles.decidir(llamada, {"enviar_respuesta": 3}, Counter())[0], "escalar")
