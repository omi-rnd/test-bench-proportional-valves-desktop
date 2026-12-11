"""
Integración: la ventana completa con una conexión falsa. Se le pasan líneas como las del Opta y se
revisan los comandos que manda y lo que muestra. Necesita pantalla: si no hay, se salta.
"""
import time
import tkinter as tk
import unittest

from banco.app import App


class ConexionFalsa:
    """Guarda los comandos en vez de mandarlos."""

    def __init__(self):
        self.activa = True
        self.enviados = []

    def conectar(self, host, puerto):
        self.activa = True

    def enviar(self, texto):
        if texto.strip():
            self.enviados.append(texto.strip())

    def cerrar(self):
        self.activa = False


def linea_m(spv=1, paso=0, manual=0, presion="0.50", estado="REPOSO", frec=20):
    return f"M,{estado},0,nan,nan,nan,{spv},0,{manual},100,15,{frec},{paso},1,{presion}"


class TestApp(unittest.TestCase):
    def setUp(self):
        self.con = ConexionFalsa()
        try:
            self.app = App(conexion=self.con)
        except tk.TclError as e:
            self.skipTest(f"sin pantalla: {e}")
        self.app.withdraw()
        self.app._cambiar_idioma("es")
        for linea in ("P,usar_p,1.000,0/1", "P,frec_ciclo,20.000,Hz", "P,duty_ciclo,50.000,%"):
            self.app._interpretar(linea)

    def tearDown(self):
        self.app.destroy()

    def recibir(self, *lineas):
        self.con.enviados.clear()
        for linea in lineas:
            self.app._interpretar(linea)
        return self.con.enviados

    def test_presion_en_bar_y_psi(self):
        self.recibir(linea_m(presion="6.20"))
        self.assertEqual(self.app.panel_presion.lbl.cget("text"), "6.20 bar   ·   89.9 psi")

    def test_sin_presion_no_se_habilita_la_valvula_de_paso(self):
        self.recibir(linea_m(presion="nan"))
        self.assertEqual(self.app.panel_paso.btn.cget("state"), "disabled")

    def test_con_presion_y_valvula_se_habilita(self):
        self.recibir(linea_m())
        self.assertEqual(self.app.panel_paso.btn.cget("state"), "normal")
        self.assertEqual(self.app.panel_pwm.btn.cget("state"), "disabled")   # falta la válvula de paso

    def test_botones_mandan_los_comandos(self):
        self.recibir(linea_m())
        self.con.enviados.clear()
        self.app._alternar_paso()
        self.assertEqual(self.con.enviados, ["paso 1"])
        self.recibir(linea_m(paso=1))
        self.con.enviados.clear()
        self.app._alternar_pwm()
        self.assertEqual(self.con.enviados, ["senal 1"])

    def test_pierde_presion_apaga_pwm_y_luego_paso(self):
        self.recibir(linea_m(paso=1, manual=2))
        self.assertEqual(self.recibir(linea_m(paso=1, manual=2, presion="nan")), ["senal 0", "paso 0"])

    def test_pierde_valvula_apaga_pwm_y_luego_paso(self):
        self.recibir(linea_m(paso=1, manual=2))
        self.assertEqual(self.recibir(linea_m(spv=0, paso=1, manual=2)), ["senal 0", "paso 0"])

    def test_se_desactiva_la_valvula_de_paso_apaga_pwm(self):
        self.recibir(linea_m(paso=1, manual=2))
        self.assertEqual(self.recibir("PASO,0"), ["senal 0"])

    def test_pide_la_presion_si_el_opta_la_apaga(self):
        self.app._t_pidio_p = time.monotonic() - 10      # ya pasaron más de 5 s
        self.assertEqual(self.recibir("P,usar_p,0.000,0/1"), ["set usar_p 1"])

    def test_no_insiste_antes_de_5_s(self):
        self.app._t_pidio_p = time.monotonic()
        self.assertEqual(self.recibir("P,usar_p,0.000,0/1"), [])

    def test_desconexion(self):
        self.recibir(linea_m(paso=1, manual=2))
        self.con.activa = False
        self.app.cola.put(("desconectado", None))
        self.app._procesar_cola()
        self.assertEqual(self.app.panel_presion.lbl.cget("text"), "Sin conexión")
        self.assertEqual(self.app.panel_paso.btn.cget("state"), "disabled")


if __name__ == "__main__":
    unittest.main()
