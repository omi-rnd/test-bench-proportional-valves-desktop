"""
Protocolo de texto con el sketch opta_durabilidad (TCP 23 / serie): lectura de las líneas que manda
el Opta y comandos que se le mandan. Sin Tk.

Líneas que se usan:
    M,estado,ciclo,v,i,t,spv,stop,manual,duty_on,frec_pwm,frec_ciclo,paso,ciclo_frec,p   (1 Hz)
    P,param,valor,unidad
    MANUAL,<0|1|2>      (2 = señal digital: el PWM de prueba en P1)
    PASO,<1|0>          (válvula de paso, relé 3)
Si cambia el formato en el sketch, actualizar este módulo.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple


def numero(texto) -> Optional[float]:
    """'nan' o texto vacío -> None; si no, float."""
    try:
        v = float(texto)
    except (TypeError, ValueError):
        return None
    return None if v != v else v


@dataclass
class LineaM:
    """Línea M del monitor. Los campos opcionales son None si el sketch no los manda (versiones viejas)."""
    estado: str
    spv: bool                           # sensor inductivo detecta la válvula
    paro: bool                          # paro de emergencia presionado
    senal: bool                         # P1 con la señal digital de prueba (manual = 2)
    frec_ciclo: Optional[float] = None
    paso: Optional[bool] = None
    trae_presion: bool = False          # el sketch manda el campo de presión
    presion: Optional[float] = None     # bar; None = nan (sin señal o usar_p = 0)


def es_linea_m(s: str) -> bool:
    return s.startswith("M,")


def leer_m(s: str) -> Optional[LineaM]:
    """Interpreta una línea M; None si viene incompleta."""
    p = s.split(",")
    if len(p) < 9:
        return None
    m = LineaM(estado=p[1], spv=p[6] == "1", paro=p[7] == "1", senal=p[8] == "2")
    if len(p) >= 12:
        m.frec_ciclo = numero(p[11])
    if len(p) >= 13:
        m.paso = p[12] == "1"
    if len(p) >= 15:
        m.trae_presion = True
        m.presion = numero(p[14])
    return m


def es_linea_p(s: str) -> bool:
    return s.startswith("P,")


def leer_p(s: str) -> Optional[Tuple[str, Optional[float]]]:
    """P,param,valor,unidad -> (param, valor); None si viene incompleta."""
    p = s.split(",")
    if len(p) < 4:
        return None
    return p[1], numero(p[2])


def es_linea_d(s: str) -> bool:
    return s.startswith(("D,", "D0,"))


def leer_manual(s: str) -> Optional[bool]:
    """MANUAL,<0|1|2> -> True si es la señal digital de prueba (2); None si no es esa línea."""
    if not s.startswith("MANUAL,"):
        return None
    return s.split(",")[1][:1] == "2"


def leer_paso(s: str) -> Optional[bool]:
    """PASO,<1|0> -> True si la válvula de paso está activada; None si no es esa línea."""
    if not s.startswith("PASO,"):
        return None
    return s.split(",")[1][:1] == "1"


# ---------- Comandos ----------
PARAMS = "params"


def set_param(nombre, valor) -> str:
    return f"set {nombre} {valor}"


def senal(encendida: bool) -> str:
    """Señal digital de prueba en P1 (a frec_ciclo, duty_ciclo % encendida). Solo en REPOSO."""
    return "senal 1" if encendida else "senal 0"


def paso(activada: bool) -> str:
    """Válvula de paso (relé 3). En cualquier estado."""
    return "paso 1" if activada else "paso 0"
