"""
Sensor de presión: transductor Lefoo LFT2000, 0-10 bar, 4-20 mA a 2 hilos, en I5 de la expansión.

El Opta lo lee solo con usar_p = 1 y manda la presión en bar en la línea M (nan = lazo abierto o fuera de
3.8-20.5 mA). La interfaz lo activa al conectar y lo muestra siempre, en bar y en psi.
Es el primer paso: sin lectura válida no se habilita nada más.
"""
from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Optional

from . import config as c


def bar_a_psi(bar: float) -> float:
    return bar * c.BAR_A_PSI


@dataclass
class Presion:
    bar: Optional[float] = None       # None = sin dato o sin señal (nan)
    recibida: bool = False            # llegó al menos una línea M con el campo de presión
    usar_p: Optional[float] = None    # usar_p que reporta el Opta (None = no se sabe todavía)

    def reiniciar(self):
        self.bar, self.recibida, self.usar_p = None, False, None

    def ok(self) -> bool:
        """Se encontró el sensor: el Opta la mide y la lectura es válida (4-20 mA)."""
        return self.recibida and self.usar_p is not None and self.usar_p > 0.5 and self.bar is not None

    def desactivada(self) -> bool:
        """El Opta reportó usar_p = 0: hay que pedirle que mida."""
        return self.usar_p is not None and self.usar_p < 0.5

    def motivo(self):
        """Por qué bloquea los pasos siguientes (None = no bloquea)."""
        if self.ok():
            return None
        return ("esperando_presion", {}) if not self.recibida or not self.usar_p else ("falta_presion", {})

    def texto(self, t, conectado):
        """(texto, color) del indicador."""
        if not conectado:
            return t("sin_conexion"), c.GRIS_SIN_CONEXION
        if not self.recibida:
            return t("esperando"), c.GRIS
        if self.desactivada():
            return t("activando_p"), c.GRIS
        if self.bar is None:
            return t("sin_senal_p"), c.ROJO
        return f"{self.bar:.2f} bar   ·   {bar_a_psi(self.bar):.1f} psi", c.AZUL_PRESION


class PanelPresion(ttk.Frame):
    def __init__(self, padre, fuentes, t):
        super().__init__(padre)
        self.t = t
        self.columnconfigure(0, weight=1)
        self.lbl_titulo = ttk.Label(self, font=fuentes.negrita)
        self.lbl_titulo.grid(row=0, column=0, sticky="w", padx=2)
        self.lbl = tk.Label(self, font=fuentes.grande, fg="white", pady=8, wraplength=520)
        self.lbl.grid(row=1, column=0, sticky="nsew", pady=(2, 0))

    def aplicar_idioma(self):
        self.lbl_titulo.config(text=self.t("titulo_presion"))

    def actualizar(self, est):
        texto, color = est.presion.texto(self.t, est.conectado)
        self.lbl.config(text=texto, bg=color)
