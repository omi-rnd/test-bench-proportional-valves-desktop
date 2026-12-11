"""Lectura de las líneas del Opta (formato de opta_durabilidad) y comandos."""
import unittest

from banco import protocolo as p


class TestNumero(unittest.TestCase):
    def test_valores(self):
        self.assertEqual(p.numero("6.200"), 6.2)
        self.assertIsNone(p.numero("nan"))
        self.assertIsNone(p.numero(""))
        self.assertIsNone(p.numero(None))


class TestLineaM(unittest.TestCase):
    def test_completa(self):
        m = p.leer_m("M,REPOSO,0,nan,nan,nan,1,0,2,100,15,20,1,1,6.20")
        self.assertEqual(m.estado, "REPOSO")
        self.assertTrue(m.spv)
        self.assertFalse(m.paro)
        self.assertTrue(m.senal)               # manual = 2: señal digital de prueba
        self.assertEqual(m.frec_ciclo, 20.0)
        self.assertTrue(m.paso)
        self.assertTrue(m.trae_presion)
        self.assertEqual(m.presion, 6.2)

    def test_presion_nan(self):
        m = p.leer_m("M,REPOSO,0,nan,nan,nan,1,0,0,100,15,20,0,1,nan")
        self.assertTrue(m.trae_presion)
        self.assertIsNone(m.presion)

    def test_manual_fija_no_es_senal(self):
        self.assertFalse(p.leer_m("M,REPOSO,0,nan,nan,nan,1,0,1,100,15,20,0,1,0").senal)

    def test_sketch_viejo_sin_campos_nuevos(self):
        m = p.leer_m("M,REPOSO,0,nan,nan,nan,1,0,0,100,15")
        self.assertIsNone(m.frec_ciclo)
        self.assertIsNone(m.paso)
        self.assertFalse(m.trae_presion)

    def test_incompleta(self):
        self.assertIsNone(p.leer_m("M,REPOSO,0"))


class TestOtrasLineas(unittest.TestCase):
    def test_p(self):
        self.assertEqual(p.leer_p("P,usar_p,1.000,0/1"), ("usar_p", 1.0))
        self.assertIsNone(p.leer_p("P,usar_p"))

    def test_manual(self):
        self.assertTrue(p.leer_manual("MANUAL,2  (senal digital)"))
        self.assertFalse(p.leer_manual("MANUAL,0"))
        self.assertIsNone(p.leer_manual("PASO,1"))

    def test_paso(self):
        self.assertTrue(p.leer_paso("PASO,1"))
        self.assertFalse(p.leer_paso("PASO,0"))
        self.assertIsNone(p.leer_paso("MANUAL,1"))

    def test_tipos(self):
        self.assertTrue(p.es_linea_d("D,1,2"))
        self.assertTrue(p.es_linea_d("D0,1,2"))
        self.assertFalse(p.es_linea_m("MANUAL,1"))


class TestComandos(unittest.TestCase):
    def test_comandos(self):
        self.assertEqual(p.set_param("usar_p", 1), "set usar_p 1")
        self.assertEqual(p.senal(True), "senal 1")
        self.assertEqual(p.senal(False), "senal 0")
        self.assertEqual(p.paso(True), "paso 1")
        self.assertEqual(p.paso(False), "paso 0")


if __name__ == "__main__":
    unittest.main()
