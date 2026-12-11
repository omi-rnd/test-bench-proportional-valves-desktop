"""
Válvula de paso del flujo: relé 3 del Opta, que enciende la bobina de un relé externo (comando
"paso 1|0", línea PASO,<1|0>). Se habilita con presión válida, válvula detectada y sin paro.
"""
from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

from . import config as c


@dataclass
class ValvulaPaso:
    activada: bool = False


class PanelPaso(ttk.Frame):
    """Botón de un solo renglón (ahorra altura en la pantalla de 800 px)."""

    def __init__(self, padre, fuentes, t, al_presionar):
        super().__init__(padre)
        self.t = t
        self.lbl_titulo = ttk.Label(self, font=fuentes.negrita)
        self.lbl_titulo.pack(anchor="w", padx=2)
        self.btn = tk.Button(self, font=fuentes.boton, command=al_presionar, bd=3, pady=6)
        self.btn.pack(fill="x", pady=(2, 6))

    def aplicar_idioma(self):
        self.lbl_titulo.config(text=self.t("titulo_paso"))

    def actualizar(self, est):
        t = self.t
        if not est.conectado:
            self.btn.config(text=t("sin_conexion"), bg=c.GRIS_SIN_CONEXION, fg="white",
                            activebackground=c.GRIS_SIN_CONEXION, state="disabled")
        elif est.paso.activada:
            self.btn.config(text=f"{t('paso_activa')}   {t('pres_desactivar')}", bg=c.VERDE, fg="white",
                            activebackground=c.VERDE_PRESIONADO, state="normal")
        elif est.motivo_paso():
            self.btn.config(text=f"{t('paso_inactiva')}   {t('no_activar')}", bg=c.GRIS_SIN_CONEXION, fg="white",
                            activebackground=c.GRIS_SIN_CONEXION, state="disabled")
        else:
            self.btn.config(text=f"{t('paso_inactiva')}   {t('pres_activar')}", bg=c.AZUL, fg="white",
                            activebackground=c.AZUL_PRESIONADO, state="normal")
