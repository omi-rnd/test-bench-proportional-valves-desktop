"""
Ventana principal: une la conexión con el Opta, el estado del banco y los paneles de cada componente.

Flujo: el hilo de Conexion deja las líneas del Opta en una cola -> _procesar_cola() las lee cada
CICLO_COLA_MS -> protocolo.py las interpreta -> se actualiza EstadoBanco -> se aplica la seguridad
(estado.py) -> cada panel se redibuja con actualizar(estado).
Los comandos al Opta solo salen de aquí (_comando).
"""
import queue
import time
import tkinter as tk
from tkinter import messagebox, ttk

from conexion import Conexion

from . import protocolo
from .comun import BarraConexion, Fuentes, LineaEstado, Registro
from .config import CICLO_COLA_MS, GEOMETRIA, REINTENTO_USAR_P_S, TAM_MINIMO
from .estado import SIN_PASO, SIN_PRESION, SIN_VALVULA, EstadoBanco
from .paso import PanelPaso
from .presion import PanelPresion
from .pwm import ContadorCiclos, GraficaSenal, PanelFrecuencias, PanelPwm
from .sensor_inductivo import PanelSensorInductivo
from .textos import Idioma


class App(tk.Tk):
    def __init__(self, conexion=None):
        """conexion: se puede pasar una falsa para las pruebas (necesita activa, conectar, enviar, cerrar)."""
        super().__init__()
        self.idioma = Idioma()
        self.t = self.idioma.t
        self.geometry(GEOMETRIA)
        self.minsize(*TAM_MINIMO)
        self.fuentes = Fuentes()

        self.cola = queue.Queue()
        self.conexion = conexion if conexion is not None else Conexion(self.cola)
        self.est = EstadoBanco()
        self.contador = ContadorCiclos()
        self._t_pidio_p = 0.0           # última vez que se mandó "set usar_p 1"

        self._construir()
        self._aplicar_idioma()
        self.after(CICLO_COLA_MS, self._procesar_cola)
        self.protocol("WM_DELETE_WINDOW", self._salir)

    # ---------- Ventana ----------
    def _construir(self):
        f, t = self.fuentes, self.t
        estilo = ttk.Style(self)
        estilo.configure("Grande.TButton", font=f.negrita, padding=(14, 8))
        estilo.configure("TLabelframe.Label", font=f.negrita)
        pad = {"padx": 12, "pady": 4}

        self.barra = BarraConexion(self, f, t, self._conectar, self._cambiar_idioma)
        self.barra.pack(fill="x", padx=12, pady=6)

        # 1. Sensor inductivo y presión, lado a lado
        fila = ttk.Frame(self)
        fila.pack(fill="x", padx=12, pady=(0, 4))
        fila.columnconfigure(0, weight=1, uniform="sensores")
        fila.columnconfigure(1, weight=1, uniform="sensores")
        self.panel_sensor = PanelSensorInductivo(fila, f, t)
        self.panel_sensor.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        self.panel_presion = PanelPresion(fila, f, t)
        self.panel_presion.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        # 2. Válvula de paso   3. PWM + contador
        self.panel_paso = PanelPaso(self, f, t, self._alternar_paso)
        self.panel_paso.pack(fill="x", padx=12)
        self.panel_pwm = PanelPwm(self, f, t, self._alternar_pwm, self._reiniciar_contador)
        self.panel_pwm.pack(fill="x", padx=12, pady=2)
        self.info = LineaEstado(self, f, t, self.idioma.motivo)
        self.info.pack(**pad)

        # 4. Frecuencia y duty   5. Gráfica   Registro
        self.frecuencias = PanelFrecuencias(self, f, t, self._enviar_param)
        self.frecuencias.pack(fill="x", **pad)
        self.grafica = GraficaSenal(self, f, t, lambda: self.est)
        self.grafica.pack(fill="x", **pad)
        self.registro = Registro(self, t)
        self.registro.pack(fill="both", expand=True, **pad)

        # Paneles que se redibujan con el estado, en orden
        self.paneles_estado = [self.frecuencias, self.panel_sensor, self.panel_presion, self.panel_paso,
                               self.panel_pwm, self.info]
        self.paneles = [self.barra, self.grafica, self.registro] + self.paneles_estado

    def _cambiar_idioma(self, codigo):
        self.idioma.codigo = codigo
        self._aplicar_idioma()

    def _aplicar_idioma(self):
        self.title(self.t("titulo"))
        for panel in self.paneles:
            panel.aplicar_idioma()
        self._actualizar()

    def _actualizar(self):
        """Redibuja todos los paneles con el estado actual."""
        self.est.conectado = self.conexion.activa
        for panel in self.paneles_estado:
            panel.actualizar(self.est)
        self.grafica.dibujar(self.est)

    def _log(self, texto):
        self.registro.agregar(texto)

    # ---------- Comandos al Opta ----------
    def _comando(self, c):
        self.conexion.enviar(c + "\n")

    def _enviar_param(self, nombre, valor):
        """Lo usan los deslizadores. Devuelve False si no hay conexión."""
        if not self.conexion.activa:
            return False
        self._comando(protocolo.set_param(nombre, valor))
        return True

    def _pedir_presion(self):
        """Activa la lectura de presión en el Opta (usar_p es un parámetro en vivo)."""
        self._t_pidio_p = time.monotonic()
        self._log(self.t("log_usar_p"))
        self._comando(protocolo.set_param("usar_p", 1))

    def _pedir_presion_si_hace_falta(self):
        """Si el Opta sigue sin medir presión (otra interfaz o "defaults" la apagaron), pedirla otra vez."""
        if self.est.presion.desactivada() and time.monotonic() - self._t_pidio_p > REINTENTO_USAR_P_S:
            self._pedir_presion()

    def _apagar_todo(self):
        """PWM y válvula de paso apagados (el PWM primero)."""
        if self.est.pwm.activo:
            self._comando(protocolo.senal(False))
        if self.est.paso.activada:
            self._comando(protocolo.paso(False))

    # ---------- Botones ----------
    def _conectar(self):
        if self.conexion.activa:
            self._apagar_todo()
            self.conexion.cerrar()
            return
        try:
            self.conexion.conectar(self.barra.ip(), int(self.barra.puerto()))
        except (OSError, ValueError) as e:
            messagebox.showerror(self.t("conexion"), self.t("error_conexion", e=e))
            return
        self.barra.poner_conectado(True)
        self._comando(protocolo.PARAMS)         # frecuencia y duty actuales para los deslizadores
        self._pedir_presion()                   # la presión se muestra en todo momento
        self._actualizar()

    def _alternar_paso(self):
        if self.est.paso.activada:
            if self.est.pwm.activo:
                self._comando(protocolo.senal(False))   # sin válvula de paso no se deja el PWM activo
            self._comando(protocolo.paso(False))
            return
        motivo = self.est.motivo_paso()
        if motivo:
            messagebox.showwarning(self.t("aviso_paso"), self.idioma.motivo(motivo), parent=self)
            return
        self._comando(protocolo.paso(True))

    def _alternar_pwm(self):
        if self.est.pwm.activo:
            self._comando(protocolo.senal(False))
            return
        motivo = self.est.motivo_pwm()
        if motivo:
            messagebox.showwarning(self.t("aviso_pwm"), self.idioma.motivo(motivo), parent=self)
            return
        self._comando(protocolo.senal(True))

    def _reiniciar_contador(self):
        self.contador.reiniciar()
        self._contar()

    def _salir(self):
        if self.conexion.activa:
            self._apagar_todo()                 # no dejar el PWM ni la válvula de paso activos al cerrar
        self.conexion.cerrar()
        self.destroy()

    # ---------- Contador ----------
    def _contar(self):
        self.contador.avanzar(self.est.pwm.activo and self.conexion.activa, self.est.pwm.frec)
        self.panel_pwm.mostrar_contador(self.contador)

    # ---------- Recepción ----------
    def _procesar_cola(self):
        while True:
            try:
                tipo, dato = self.cola.get_nowait()
            except queue.Empty:
                break
            if tipo == "linea":
                try:
                    self._interpretar(dato)
                except Exception as e:   # noqa: BLE001 - una línea rara no debe tumbar la ventana
                    self._log(f"# Error: {dato!r}: {e}")
            elif tipo == "desconectado":
                self._contar()
                self._log(self.t("log_desconectado"))
                self.barra.poner_conectado(False)
                self.est.al_desconectar()
                self._actualizar()
        self._contar()
        self.after(CICLO_COLA_MS, self._procesar_cola)

    def _interpretar(self, linea):
        s = linea.strip()
        if protocolo.es_linea_m(s):             # monitor 1 Hz: estado, sensores, paro, salidas, presión
            m = protocolo.leer_m(s)
            if m:
                self._aplicar_m(m)
            return
        if protocolo.es_linea_d(s):
            return
        if protocolo.es_linea_p(s):
            p = protocolo.leer_p(s)
            if p:
                self._param(*p)
            return
        self._log(linea)
        senal = protocolo.leer_manual(s)
        if senal is not None:
            self._poner_pwm(senal)
            self._actualizar()
            return
        paso = protocolo.leer_paso(s)
        if paso is not None:
            self.est.paso.activada = paso
            if self.est.pwm.activo and not paso:
                self._log(self.t("log_sin_paso"))
                self._comando(protocolo.senal(False))
            self._actualizar()

    def _aplicar_m(self, m):
        est = self.est
        est.estado_opta, est.paro = m.estado, m.paro
        est.sensor.detecta = m.spv
        self._poner_pwm(m.senal)
        self._param("frec_ciclo", m.frec_ciclo)
        if m.paso is not None:
            est.paso.activada = m.paso
        if m.trae_presion:
            est.presion.recibida = True
            est.presion.bar = m.presion
        self._pedir_presion_si_hace_falta()
        self._seguridad()
        self._actualizar()

    def _seguridad(self):
        """Sin presión o sin válvula detectada se apagan el PWM y la válvula de paso; sin válvula de paso,
        el PWM."""
        accion = self.est.accion_seguridad()
        if accion in (SIN_PRESION, SIN_VALVULA):
            self._log(self.t("log_" + accion))
            self._apagar_todo()
        elif accion == SIN_PASO:
            self._log(self.t("log_sin_paso"))
            self._comando(protocolo.senal(False))

    def _poner_pwm(self, activo):
        if activo != self.est.pwm.activo:
            self._contar()                      # cerrar el tramo con el estado anterior
        self.est.pwm.activo = activo

    def _param(self, nombre, valor):
        if nombre == "usar_p":
            if valor is not None:
                self.est.presion.usar_p = valor
                self._pedir_presion_si_hace_falta()
                self.panel_presion.actualizar(self.est)
            return
        if valor is None or not self.frecuencias.maneja(nombre):
            return
        self._contar()                          # el tramo anterior se cuenta con la frecuencia anterior
        if nombre == "frec_ciclo":
            self.est.pwm.frec = valor
        else:
            self.est.pwm.duty = valor
        self.frecuencias.poner(nombre, valor)
        self._actualizar()
