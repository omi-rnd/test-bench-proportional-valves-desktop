"""
PWM de la válvula en P1: señal digital de prueba que genera la expansión (comando "senal 1|0", línea
MANUAL,2 = activa) a frec_ciclo (0-55 Hz, 0 Hz = P1 apagada) y encendida duty_ciclo % del periodo.
Solo en REPOSO y con la válvula de paso activada.

Incluye el botón, el contador de ciclos (frecuencia x tiempo: el Opta no cuenta los pulsos), los
deslizadores de frecuencia y duty (en vivo) y la gráfica de la señal enviada (no es una medición).
"""
from __future__ import annotations

import time
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Optional

from . import config as c
from .comun import Deslizador


# =====================================================================
#  Estado y cálculos (sin Tk)
# =====================================================================
@dataclass
class Pwm:
    activo: bool = False              # señal de prueba activa en P1
    frec: Optional[float] = None      # frec_ciclo (Hz)
    duty: Optional[float] = None      # duty_ciclo (%)


class ContadorCiclos:
    """Pulsos del PWM mientras está activo, calculados como frecuencia x tiempo. `reloj` se puede
    cambiar para probarlo."""

    def __init__(self, reloj=time.monotonic):
        self._reloj = reloj
        self._t_ultimo = reloj()
        self.ciclos = 0.0
        self.t_activo = 0.0           # segundos con el PWM activo

    def avanzar(self, activo: bool, frec: Optional[float]):
        """Suma el tramo desde la última llamada con el estado que tenía ese tramo. Llamarlo antes de
        cambiar el PWM o la frecuencia."""
        ahora = self._reloj()
        dt = ahora - self._t_ultimo
        self._t_ultimo = ahora
        if activo:
            self.t_activo += dt
            if frec:
                self.ciclos += frec * dt

    def reiniciar(self):
        self.ciclos = 0.0
        self.t_activo = 0.0

    def texto_ciclos(self) -> str:
        return f"{int(self.ciclos):,}"

    def texto_tiempo(self) -> str:
        s = int(self.t_activo)
        return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def calcular_senal(frec: float, duty: float, v_fuente: float):
    """(periodo_ms, encendida_ms, promedio_V) de la onda cuadrada enviada."""
    periodo_ms = 1000.0 / frec
    return periodo_ms, periodo_ms * duty / 100.0, v_fuente * duty / 100.0


# =====================================================================
#  Paneles
# =====================================================================
class PanelPwm(ttk.Frame):
    """Botón del PWM y contador de ciclos."""

    def __init__(self, padre, fuentes, t, al_presionar, al_reiniciar):
        super().__init__(padre)
        self.t = t
        self.btn = tk.Button(self, font=fuentes.boton, command=al_presionar, bd=3, pady=4)
        self.btn.pack(side="left", fill="both", expand=True)

        self.frm_ciclos = ttk.LabelFrame(self)
        self.frm_ciclos.pack(side="left", fill="y", padx=(10, 0))
        self.lbl_ciclos_t = ttk.Label(self.frm_ciclos, font=fuentes.normal)
        self.lbl_ciclos_t.grid(row=0, column=0, sticky="w", padx=8)
        self.lbl_ciclos = ttk.Label(self.frm_ciclos, text="0", font=fuentes.contador, width=9, anchor="e")
        self.lbl_ciclos.grid(row=0, column=1, sticky="e", padx=8)
        self.lbl_tiempo_t = ttk.Label(self.frm_ciclos, font=fuentes.normal)
        self.lbl_tiempo_t.grid(row=1, column=0, sticky="w", padx=8)
        self.lbl_tiempo = ttk.Label(self.frm_ciclos, text="00:00:00", font=fuentes.negrita)
        self.lbl_tiempo.grid(row=1, column=1, sticky="e", padx=8)
        self.btn_reiniciar = ttk.Button(self.frm_ciclos, command=al_reiniciar)
        self.btn_reiniciar.grid(row=2, column=0, columnspan=2, sticky="we", padx=8, pady=(4, 2))
        self.lbl_nota = ttk.Label(self.frm_ciclos, font=fuentes.chica, foreground=c.GRIS_TEXTO)
        self.lbl_nota.grid(row=3, column=0, columnspan=2, sticky="w", padx=8, pady=(0, 4))

    def aplicar_idioma(self):
        self.frm_ciclos.config(text=self.t("marco_ciclos"))
        self.lbl_ciclos_t.config(text=self.t("ciclos"))
        self.lbl_tiempo_t.config(text=self.t("tiempo"))
        self.btn_reiniciar.config(text=self.t("reiniciar"))
        self.lbl_nota.config(text=self.t("nota_ciclos"))

    def actualizar(self, est):
        t, pwm = self.t, est.pwm
        if not est.conectado:
            self.btn.config(text=t("sin_conexion"), bg=c.GRIS_SIN_CONEXION, fg="white",
                            activebackground=c.GRIS_SIN_CONEXION, state="disabled")
        elif pwm.activo:
            frec = f" – {pwm.frec:.0f} Hz" if pwm.frec is not None else ""
            texto = t("pwm_activo") + frec + (t("p1_apagada") if pwm.frec == 0 else "")
            self.btn.config(text=f"{texto}\n{t('pres_apagar')}", bg=c.VERDE, fg="white",
                            activebackground=c.VERDE_PRESIONADO, state="normal")
        elif est.motivo_pwm():
            self.btn.config(text=f"{t('pwm_apagado')}\n{t('no_activar')}", bg=c.GRIS_SIN_CONEXION, fg="white",
                            activebackground=c.GRIS_SIN_CONEXION, state="disabled")
        else:
            self.btn.config(text=f"{t('pwm_apagado')}\n{t('pres_activar')}", bg=c.AZUL, fg="white",
                            activebackground=c.AZUL_PRESIONADO, state="normal")

    def mostrar_contador(self, contador):
        self.lbl_ciclos.config(text=contador.texto_ciclos())
        self.lbl_tiempo.config(text=contador.texto_tiempo())


class PanelFrecuencias(ttk.LabelFrame):
    """Deslizadores de frec_ciclo y duty_ciclo (mandan "set" en vivo)."""

    def __init__(self, padre, fuentes, t, enviar):
        super().__init__(padre)
        self.t = t
        self.d_frec = Deslizador(self, 0, "frec_ciclo", c.FREC_MIN_HZ, c.FREC_MAX_HZ, "Hz", fuentes, t, enviar,
                                 decimales=1)
        self.d_duty = Deslizador(self, 1, "duty_ciclo", c.DUTY_MIN, c.DUTY_MAX, "%", fuentes, t, enviar)
        self.deslizadores = {"frec_ciclo": self.d_frec, "duty_ciclo": self.d_duty}

    def maneja(self, param):
        return param in self.deslizadores

    def poner(self, param, valor):
        self.deslizadores[param].poner(valor)

    def aplicar_idioma(self):
        self.config(text=self.t("marco_pwm"))
        self.d_frec.titulo.config(text=self.t("frecuencia"))
        self.d_duty.titulo.config(text=self.t("duty"))

    def actualizar(self, est):
        for d, valor in ((self.d_frec, est.pwm.frec), (self.d_duty, est.pwm.duty)):
            d.habilitar(est.conectado)
            if est.conectado:
                d.mostrar(valor)


class GraficaSenal(ttk.LabelFrame):
    """Onda cuadrada de 0 V al voltaje de la fuente del módulo MOSFET, con su promedio."""

    def __init__(self, padre, fuentes, t, obtener_estado):
        super().__init__(padre)
        self.t, self.f, self._estado = t, fuentes, obtener_estado
        fila = ttk.Frame(self)
        fila.pack(fill="x", padx=8, pady=(2, 0))
        self.lbl_fuente = ttk.Label(fila, font=fuentes.normal)
        self.lbl_fuente.pack(side="left")
        self.var_fuente = tk.StringVar(value=f"{c.V_FUENTE_DEFECTO:g}")
        sp = tk.Spinbox(fila, from_=0, to=36, increment=0.5, width=6, textvariable=self.var_fuente,
                        font=fuentes.normal, command=self.redibujar)
        sp.pack(side="left", padx=4)
        sp.bind("<KeyRelease>", lambda e: self.redibujar())
        ttk.Label(fila, text="V", font=fuentes.normal).pack(side="left")
        self.lbl_resumen = ttk.Label(fila, font=fuentes.negrita)
        self.lbl_resumen.pack(side="right")
        self.canvas = tk.Canvas(self, height=110, bg="white", highlightthickness=0)
        self.canvas.pack(fill="x", padx=8, pady=6)
        self.canvas.bind("<Configure>", lambda e: self.redibujar())

    def aplicar_idioma(self):
        self.config(text=self.t("marco_grafica"))
        self.lbl_fuente.config(text=self.t("fuente"))

    def _v_fuente(self):
        try:
            v = float(self.var_fuente.get().replace(",", "."))
        except ValueError:
            return None
        return v if v >= 0 else None

    def redibujar(self):
        self.dibujar(self._estado())

    def dibujar(self, est):
        t, f, cv, pwm = self.t, self.f, self.canvas, est.pwm
        cv.delete("all")
        ancho, alto = max(cv.winfo_width(), 200), max(cv.winfo_height(), 80)
        izq, der, arr, aba = 56, 16, 16, 28
        x0, x1, y0, y1 = izq, ancho - der, alto - aba, arr          # y0 = 0 V, y1 = V fuente
        v = self._v_fuente()
        activa = pwm.activo and est.conectado and v is not None and pwm.frec and pwm.duty
        # Ejes
        cv.create_line(x0, y1 - 6, x0, y0, x1, y0, fill=c.GRIS)
        cv.create_text(x0 - 8, y0, text="0 V", anchor="e", font=f.chica, fill=c.GRIS_TEXTO)
        if v is not None:
            cv.create_text(x0 - 8, y1, text=f"{v:g} V", anchor="e", font=f.chica, fill=c.GRIS_TEXTO)
            cv.create_line(x0 - 4, y1, x0, y1, fill=c.GRIS)
        if not activa:
            cv.create_line(x0, y0, x1, y0, fill=c.VERDE, width=3)
            cv.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=t("senal_apagada"), font=f.negrita, fill=c.GRIS)
            self.lbl_resumen.config(text="")
            return
        periodo_ms, on_ms, prom = calcular_senal(pwm.frec, pwm.duty, v)
        px = (x1 - x0) / (periodo_ms * c.PERIODOS_GRAFICA)          # píxeles por ms
        # Onda cuadrada: ON (v) durante on_ms, OFF (0 V) el resto, PERIODOS_GRAFICA veces
        puntos = []
        for k in range(c.PERIODOS_GRAFICA):
            xa = x0 + k * periodo_ms * px
            xb = xa + on_ms * px
            xc = x0 + (k + 1) * periodo_ms * px
            puntos += [xa, y0, xa, y1, xb, y1, xb, y0, xc, y0]
        cv.create_line(*puntos, fill=c.VERDE, width=3)
        # Promedio
        yp = y0 - (y0 - y1) * (prom / v if v else 0)
        cv.create_line(x0, yp, x1, yp, fill=c.NARANJA, width=2, dash=(6, 4))
        cv.create_text(x1 - 4, yp - 4, text=f"{t('promedio')} {prom:.1f} V", anchor="se", font=f.negrita,
                       fill=c.NARANJA)
        # Escala de tiempo: cada periodo
        for k in range(c.PERIODOS_GRAFICA + 1):
            x = x0 + k * periodo_ms * px
            cv.create_line(x, y0, x, y0 + 4, fill=c.GRIS)
            ancla = "nw" if k == 0 else "ne" if k == c.PERIODOS_GRAFICA else "n"   # que no se corte en las orillas
            cv.create_text(x, y0 + 6, text=f"{k * periodo_ms:.0f} ms", anchor=ancla, font=f.chica, fill=c.GRIS_TEXTO)
        self.lbl_resumen.config(text=f"{t('periodo')} {periodo_ms:.1f} ms  ·  {t('encendida')} "
                                     f"{on_ms:.1f} ms  ·  {t('promedio')} {prom:.1f} V")
