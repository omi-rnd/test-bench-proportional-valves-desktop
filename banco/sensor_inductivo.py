"""
Sensor inductivo Balluff (I1 del Opta): detecta si hay válvula en el slot (campo spv de la línea M,
con filtro de 50 ms en el sketch). Sin detección no se habilita la válvula de paso.
"""
from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Optional

from . import config as c


@dataclass
class SensorInductivo:
    detecta: Optional[bool] = None    # None = sin dato del Opta todavía

    def reiniciar(self):
        self.detecta = None

    def motivo(self):
        """Por qué bloquea los pasos siguientes (None = no bloquea)."""
        return None if self.detecta else ("falta_valvula", {})

    def texto(self, t, conectado):
        """(texto, color) del indicador."""
        if not conectado:
            return t("sin_conexion"), c.GRIS_SIN_CONEXION
        if self.detecta is None:
            return t("esperando"), c.GRIS
        if self.detecta:
            return t("detecta"), c.VERDE
        return t("no_detecta"), c.GRIS


class PanelSensorInductivo(ttk.Frame):
    def __init__(self, padre, fuentes, t):
        super().__init__(padre)
        self.t = t
        self.columnconfigure(0, weight=1)
        self.lbl_titulo = ttk.Label(self, font=fuentes.negrita)
        self.lbl_titulo.grid(row=0, column=0, sticky="w", padx=2)
        self.lbl = tk.Label(self, font=fuentes.grande, fg="white", pady=8)
        self.lbl.grid(row=1, column=0, sticky="nsew", pady=(2, 0))

    def aplicar_idioma(self):
        self.lbl_titulo.config(text=self.t("sensor"))

    def actualizar(self, est):
        texto, color = est.sensor.texto(self.t, est.conectado)
        self.lbl.config(text=texto, bg=color)
