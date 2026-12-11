"""
Piezas de la ventana que no son de un componente del banco: fuentes, deslizador, barra de conexión,
línea de estado y registro.
"""
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from . import config as c
from .textos import IDIOMA_DEFECTO, IDIOMAS


class Fuentes:
    """Tipos de letra (grandes, para la pantalla táctil)."""

    def __init__(self):
        base = tkfont.nametofont("TkDefaultFont")
        self.normal = base.copy(); self.normal.configure(size=12)
        self.negrita = base.copy(); self.negrita.configure(size=12, weight="bold")
        self.grande = base.copy(); self.grande.configure(size=24, weight="bold")
        self.boton = base.copy(); self.boton.configure(size=18, weight="bold")
        self.contador = base.copy(); self.contador.configure(size=26, weight="bold")
        self.chica = base.copy(); self.chica.configure(size=10)


class Deslizador:
    """Deslizador táctil para un parámetro en vivo del Opta. Lo manda mientras se arrastra (como
    máximo uno cada ENVIO_DESLIZADOR_MS) y se actualiza con lo que reporta el Opta sin reenviarlo.

    enviar(param, valor) -> bool: lo manda la ventana; devuelve False si no se pudo (sin conexión).
    """

    def __init__(self, padre, fila, param, desde, hasta, unidad, fuentes, t, enviar, decimales=0):
        self.param, self.unidad, self.dec = param, unidad, decimales
        self.desde, self.hasta = desde, hasta
        self.t, self._enviar_param = t, enviar
        self.pendiente = self.enviado = None
        self.ajustando = False
        self.titulo = ttk.Label(padre, font=fuentes.normal)
        self.titulo.grid(row=fila, column=0, sticky="w", padx=(8, 4))
        self.escala = tk.Scale(padre, from_=desde, to=hasta, orient="horizontal", resolution=1,
                               length=320, width=26, sliderlength=44, showvalue=False,
                               command=self._movido, state="disabled")
        self.escala.grid(row=fila, column=1, pady=3)
        self.lbl = tk.Label(padre, text="—", font=fuentes.negrita, width=13, anchor="w")
        self.lbl.grid(row=fila, column=2, sticky="w", padx=4)

    def texto(self, v):
        if self.unidad == "Hz" and v == 0:
            return f"0 Hz · {self.t('apagada')}"     # 0 Hz = válvula apagada
        return f"{v:.{self.dec}f} {self.unidad}"

    def _movido(self, valor):
        v = int(float(valor))
        self.lbl.config(text=self.texto(v))
        if self.ajustando:
            return
        if self.pendiente is None:
            self.escala.after(c.ENVIO_DESLIZADOR_MS, self._enviar)
        self.pendiente = v

    def _enviar(self):
        v, self.pendiente = self.pendiente, None
        if v is not None and v != self.enviado and self._enviar_param(self.param, v):
            self.enviado = v

    def poner(self, v):
        """Valor reportado por el Opta. Fuera del rango del deslizador se muestra tal cual."""
        if v is None:
            return
        self.enviado = v
        if self.pendiente is not None:        # el operador lo está moviendo: no pelear con él
            return
        self.ajustando = True
        self.escala.set(min(max(v, self.desde), self.hasta))
        self.escala.update_idletasks()
        self.ajustando = False
        self.lbl.config(text=self.texto(v))

    def mostrar(self, v):
        """Vuelve a escribir el valor (por ejemplo, al cambiar de idioma)."""
        if v is not None:
            self.lbl.config(text=self.texto(v))

    def habilitar(self, si):
        self.escala.config(state="normal" if si else "disabled")
        if not si:
            self.lbl.config(text="—")


class BarraConexion(ttk.Frame):
    """IP, puerto, Conectar / Desconectar e idioma."""

    def __init__(self, padre, fuentes, t, al_conectar, al_cambiar_idioma):
        super().__init__(padre)
        self.t = t
        self.lbl_ip = ttk.Label(self, font=fuentes.normal)
        self.lbl_ip.pack(side="left")
        self.var_ip = tk.StringVar(value=c.IP_DEFECTO)
        ttk.Entry(self, textvariable=self.var_ip, width=15, font=fuentes.normal).pack(side="left", padx=4)
        self.lbl_puerto = ttk.Label(self, font=fuentes.normal)
        self.lbl_puerto.pack(side="left", padx=(8, 0))
        self.var_puerto = tk.StringVar(value=str(c.PUERTO_DEFECTO))
        ttk.Entry(self, textvariable=self.var_puerto, width=6, font=fuentes.normal).pack(side="left", padx=4)
        self.btn_conectar = ttk.Button(self, style="Grande.TButton", command=al_conectar)
        self.btn_conectar.pack(side="left", padx=8)
        self.lbl_conexion = ttk.Label(self, font=fuentes.normal)
        self.lbl_conexion.pack(side="left")

        # Idioma: lista desplegable (solo lectura)
        nombre_defecto = next(n for n, cod in IDIOMAS.items() if cod == IDIOMA_DEFECTO)
        self.var_idioma = tk.StringVar(value=nombre_defecto)
        cmb = ttk.Combobox(self, textvariable=self.var_idioma, values=list(IDIOMAS), state="readonly",
                           width=10, font=fuentes.normal)
        cmb.pack(side="right")
        cmb.bind("<<ComboboxSelected>>", lambda e: al_cambiar_idioma(IDIOMAS[self.var_idioma.get()]))
        self.option_add("*TCombobox*Listbox.font", fuentes.normal)     # letra grande también en la lista
        self.lbl_idioma = ttk.Label(self, font=fuentes.normal)
        self.lbl_idioma.pack(side="right", padx=(0, 6))
        self._conectado = False

    def ip(self):
        return self.var_ip.get().strip()

    def puerto(self):
        return self.var_puerto.get()

    def poner_conectado(self, conectado):
        self._conectado = conectado
        self.btn_conectar.config(text=self.t("desconectar") if conectado else self.t("conectar"))
        self.lbl_conexion.config(text=self.t("conectado") if conectado else self.t("desconectado"))

    def aplicar_idioma(self):
        self.lbl_ip.config(text=self.t("ip"))
        self.lbl_puerto.config(text=self.t("puerto"))
        self.lbl_idioma.config(text=self.t("idioma"))
        self.poner_conectado(self._conectado)


class LineaEstado(ttk.Label):
    """Estado del Opta, paro y qué falta para el siguiente paso."""

    def __init__(self, padre, fuentes, t, texto_motivo):
        super().__init__(padre, font=fuentes.negrita)
        self.t, self.texto_motivo = t, texto_motivo

    def aplicar_idioma(self):
        pass                                    # se reescribe en actualizar()

    def actualizar(self, est):
        if not est.conectado:
            self.config(text="")
            return
        partes = [f"{self.t('opta')}: {est.estado_opta or '—'}"]
        if est.paro:
            partes.append(self.t("paro"))
        motivo = None if est.pwm.activo else est.motivo_pwm()
        aviso = bool(motivo) and est.sensor.detecta is not None    # sin datos del Opta todavía no se avisa
        if aviso:
            partes.append(self.texto_motivo(motivo))
        self.config(text="   ·   ".join(partes), foreground=c.ROJO if (est.paro or aviso) else "black")


class Registro(ttk.LabelFrame):
    """Mensajes del Opta y de la interfaz."""

    def __init__(self, padre, t):
        super().__init__(padre)
        self.t = t
        self.txt = tk.Text(self, font="TkFixedFont", height=5, state="disabled")
        sb = ttk.Scrollbar(self, command=self.txt.yview)
        self.txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.txt.pack(fill="both", expand=True)

    def aplicar_idioma(self):
        self.config(text=self.t("registro"))

    def agregar(self, texto):
        self.txt.config(state="normal")
        self.txt.insert("end", texto + "\n")
        if int(self.txt.index("end-1c").split(".")[0]) > c.LINEAS_REGISTRO_MAX:
            self.txt.delete("1.0", "500.0")
        self.txt.see("end")
        self.txt.config(state="disabled")
