"""Componentes: presión (bar -> psi y textos), sensor inductivo, contador de ciclos y señal PWM."""
import unittest

from banco import config as c
from banco.presion import Presion, bar_a_psi
from banco.pwm import ContadorCiclos, calcular_senal
from banco.sensor_inductivo import SensorInductivo
from banco.textos import TEXTOS, Idioma

t = Idioma("es").t


class TestPresion(unittest.TestCase):
    def test_bar_a_psi(self):
        self.assertAlmostEqual(bar_a_psi(1.0), 14.5038, places=4)
        self.assertAlmostEqual(bar_a_psi(10.0), 145.038, places=3)    # escala completa del LFT2000
        self.assertEqual(bar_a_psi(0.0), 0.0)

    def test_texto_con_lectura(self):
        p = Presion(bar=3.45, recibida=True, usar_p=1.0)
        self.assertEqual(p.texto(t, True), ("3.45 bar   ·   50.0 psi", c.AZUL_PRESION))

    def test_texto_sin_senal_en_rojo(self):
        texto, color = Presion(bar=None, recibida=True, usar_p=1.0).texto(t, True)
        self.assertEqual((texto, color), (t("sin_senal_p"), c.ROJO))

    def test_texto_activando(self):
        self.assertEqual(Presion(recibida=True, usar_p=0.0).texto(t, True)[0], t("activando_p"))

    def test_texto_sin_conexion(self):
        self.assertEqual(Presion(bar=1.0, recibida=True, usar_p=1.0).texto(t, False)[0], t("sin_conexion"))

    def test_ok(self):
        self.assertTrue(Presion(bar=0.0, recibida=True, usar_p=1.0).ok())   # 0 bar es una lectura válida
        self.assertFalse(Presion(bar=None, recibida=True, usar_p=1.0).ok())
        self.assertFalse(Presion(bar=1.0, recibida=True, usar_p=0.0).ok())


class TestSensorInductivo(unittest.TestCase):
    def test_textos(self):
        self.assertEqual(SensorInductivo(True).texto(t, True), (t("detecta"), c.VERDE))
        self.assertEqual(SensorInductivo(False).texto(t, True)[0], t("no_detecta"))
        self.assertEqual(SensorInductivo(None).texto(t, True)[0], t("esperando"))

    def test_motivo(self):
        self.assertIsNone(SensorInductivo(True).motivo())
        self.assertEqual(SensorInductivo(None).motivo(), ("falta_valvula", {}))


class TestContador(unittest.TestCase):
    def test_cuenta_solo_activo(self):
        reloj = [0.0]
        cont = ContadorCiclos(reloj=lambda: reloj[0])
        reloj[0] = 2.0; cont.avanzar(True, 20)     # 2 s a 20 Hz
        reloj[0] = 5.0; cont.avanzar(False, 20)    # 3 s apagado: no cuenta
        self.assertEqual(cont.ciclos, 40)
        self.assertEqual(cont.t_activo, 2.0)
        self.assertEqual(cont.texto_tiempo(), "00:00:02")

    def test_cero_hz_cuenta_tiempo_pero_no_ciclos(self):
        reloj = [0.0]
        cont = ContadorCiclos(reloj=lambda: reloj[0])
        reloj[0] = 10.0; cont.avanzar(True, 0)
        self.assertEqual((cont.ciclos, cont.t_activo), (0, 10.0))

    def test_reiniciar(self):
        reloj = [0.0]
        cont = ContadorCiclos(reloj=lambda: reloj[0])
        reloj[0] = 3700.0; cont.avanzar(True, 1)
        self.assertEqual(cont.texto_tiempo(), "01:01:40")
        self.assertEqual(cont.texto_ciclos(), "3,700")
        cont.reiniciar()
        self.assertEqual((cont.ciclos, cont.t_activo), (0, 0))


class TestSenal(unittest.TestCase):
    def test_20hz_50(self):
        self.assertEqual(calcular_senal(20, 50, 12.0), (50.0, 25.0, 6.0))

    def test_55hz(self):
        periodo, on, prom = calcular_senal(55, 50, 12.0)
        self.assertAlmostEqual(periodo, 18.18, places=2)
        self.assertAlmostEqual(on, 9.09, places=2)


class TestTextos(unittest.TestCase):
    def test_mismas_claves_en_los_dos_idiomas(self):
        self.assertEqual(set(TEXTOS["es"]), set(TEXTOS["en"]))


if __name__ == "__main__":
    unittest.main()
