"""Orden de los pasos (presión -> válvula detectada -> válvula de paso -> PWM) y seguridad."""
import unittest

from banco.estado import SIN_PASO, SIN_PRESION, SIN_VALVULA, EstadoBanco


def estado_listo():
    """Todo listo para activar la válvula de paso: presión válida, válvula detectada, sin paro, REPOSO."""
    est = EstadoBanco(conectado=True, estado_opta="REPOSO")
    est.presion.recibida, est.presion.usar_p, est.presion.bar = True, 1.0, 0.5
    est.sensor.detecta = True
    return est


class TestOrden(unittest.TestCase):
    def test_sin_datos_espera_la_presion(self):
        self.assertEqual(EstadoBanco(conectado=True).motivo_paso(), ("esperando_presion", {}))

    def test_usar_p_apagado_espera_la_presion(self):
        est = estado_listo()
        est.presion.usar_p = 0.0
        self.assertEqual(est.motivo_paso(), ("esperando_presion", {}))

    def test_presion_sin_senal_bloquea(self):
        est = estado_listo()
        est.presion.bar = None
        self.assertEqual(est.motivo_paso(), ("falta_presion", {}))

    def test_la_presion_va_antes_que_la_valvula(self):
        est = estado_listo()
        est.presion.bar = None
        est.sensor.detecta = False
        self.assertEqual(est.motivo_paso(), ("falta_presion", {}))

    def test_sin_valvula_bloquea(self):
        est = estado_listo()
        est.sensor.detecta = False
        self.assertEqual(est.motivo_paso(), ("falta_valvula", {}))

    def test_paro_bloquea(self):
        est = estado_listo()
        est.paro = True
        self.assertEqual(est.motivo_paso(), ("liberar_paro", {}))

    def test_listo_para_valvula_de_paso(self):
        self.assertIsNone(estado_listo().motivo_paso())

    def test_pwm_necesita_valvula_de_paso(self):
        self.assertEqual(estado_listo().motivo_pwm(), ("falta_paso", {}))

    def test_pwm_solo_en_reposo(self):
        est = estado_listo()
        est.paso.activada = True
        est.estado_opta = "CORRIENDO"
        self.assertEqual(est.motivo_pwm(), ("no_reposo", {"e": "CORRIENDO"}))

    def test_listo_para_pwm(self):
        est = estado_listo()
        est.paso.activada = True
        self.assertIsNone(est.motivo_pwm())


class TestSeguridad(unittest.TestCase):
    def setUp(self):
        self.est = estado_listo()
        self.est.paso.activada = True
        self.est.pwm.activo = True

    def test_todo_bien_no_apaga(self):
        self.assertIsNone(self.est.accion_seguridad())

    def test_pierde_presion(self):
        self.est.presion.bar = None
        self.assertEqual(self.est.accion_seguridad(), SIN_PRESION)

    def test_pierde_valvula(self):
        self.est.sensor.detecta = False
        self.assertEqual(self.est.accion_seguridad(), SIN_VALVULA)

    def test_presion_tiene_prioridad(self):
        self.est.presion.bar = None
        self.est.sensor.detecta = False
        self.assertEqual(self.est.accion_seguridad(), SIN_PRESION)

    def test_sin_valvula_de_paso_apaga_pwm(self):
        self.est.paso.activada = False
        self.assertEqual(self.est.accion_seguridad(), SIN_PASO)

    def test_sin_nada_activo_no_hace_nada(self):
        self.est.paso.activada = self.est.pwm.activo = False
        self.est.presion.bar = None
        self.assertIsNone(self.est.accion_seguridad())


class TestDesconexion(unittest.TestCase):
    def test_al_desconectar(self):
        est = estado_listo()
        est.paso.activada = est.pwm.activo = est.paro = True
        est.pwm.frec, est.pwm.duty = 20.0, 50.0
        est.al_desconectar()
        self.assertFalse(est.paso.activada or est.pwm.activo or est.paro)
        self.assertIsNone(est.sensor.detecta)
        self.assertFalse(est.presion.recibida)
        self.assertIsNone(est.presion.usar_p)
        self.assertEqual((est.pwm.frec, est.pwm.duty), (20.0, 50.0))   # se conservan


if __name__ == "__main__":
    unittest.main()
