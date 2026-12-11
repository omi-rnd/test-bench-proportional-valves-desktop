"""
Estado del banco: junta los cuatro componentes y aplica el orden de la prueba y la seguridad.

Orden en que se habilitan los pasos:
    presión válida -> válvula detectada (sensor inductivo) -> válvula de paso -> PWM en P1.
Los motivos se devuelven como (clave, argumentos) para que la ventana los traduzca (textos.py).
No crea ventanas: se prueba sin pantalla (pruebas/test_estado.py).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .paso import ValvulaPaso
from .presion import Presion
from .pwm import Pwm
from .sensor_inductivo import SensorInductivo

# Acciones de seguridad (las ejecuta app.py)
SIN_PRESION = "sin_presion"     # apagar PWM y válvula de paso
SIN_VALVULA = "sin_valvula"     # apagar PWM y válvula de paso
SIN_PASO = "sin_paso"           # apagar solo el PWM


@dataclass
class EstadoBanco:
    conectado: bool = False
    estado_opta: Optional[str] = None     # REPOSO, CORRIENDO, ...
    paro: bool = False
    presion: Presion = field(default_factory=Presion)
    sensor: SensorInductivo = field(default_factory=SensorInductivo)
    paso: ValvulaPaso = field(default_factory=ValvulaPaso)
    pwm: Pwm = field(default_factory=Pwm)

    def al_desconectar(self):
        """Lo que deja de ser válido sin conexión (la frecuencia y el duty se conservan)."""
        self.estado_opta, self.paro = None, False
        self.presion.reiniciar()
        self.sensor.reiniciar()
        self.paso.activada = False
        self.pwm.activo = False

    def motivo_paso(self):
        """Por qué no se puede activar la válvula de paso (None = sí se puede). La presión va primero."""
        motivo = self.presion.motivo() or self.sensor.motivo()
        if motivo:
            return motivo
        if self.paro:
            return ("liberar_paro", {})
        return None

    def motivo_pwm(self):
        """Por qué no se puede activar el PWM: lo de la válvula de paso, más la válvula de paso activada
        y el Opta en REPOSO (None = sí se puede)."""
        motivo = self.motivo_paso()
        if motivo:
            return motivo
        if not self.paso.activada:
            return ("falta_paso", {})
        if self.estado_opta and self.estado_opta != "REPOSO":
            return ("no_reposo", {"e": self.estado_opta})
        return None

    def accion_seguridad(self) -> Optional[str]:
        """Qué apagar tras una línea M: sin presión o sin válvula no se dejan el PWM ni la válvula de
        paso; sin válvula de paso no se deja el PWM."""
        algo_activo = self.pwm.activo or self.paso.activada
        if not self.presion.ok() and algo_activo:
            return SIN_PRESION
        if not self.sensor.detecta and algo_activo:
            return SIN_VALVULA
        if self.pwm.activo and not self.paso.activada:
            return SIN_PASO
        return None
