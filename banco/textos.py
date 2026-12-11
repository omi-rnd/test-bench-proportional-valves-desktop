"""Textos de la ventana en español e inglés (los mensajes del Opta en el registro no se traducen)."""

IDIOMA_DEFECTO = "en"
IDIOMAS = {"English": "en", "Español": "es"}   # nombre en la lista desplegable -> código

TEXTOS = {
    "es": {
        "titulo": "Banco de pruebas – presión + sensor + PWM", "idioma": "Idioma:",
        "ip": "IP:", "puerto": "Puerto:", "conectar": "Conectar", "desconectar": "Desconectar",
        "conectado": "Conectado", "desconectado": "Desconectado",
        "sensor": "Sensor inductivo (I1)", "sin_conexion": "Sin conexión", "esperando": "Esperando datos del Opta…",
        "detecta": "DETECTA LA VÁLVULA", "no_detecta": "NO DETECTA LA VÁLVULA",
        "pwm_activo": "PWM ACTIVO", "p1_apagada": "  (0 Hz: P1 apagada)", "pres_apagar": "(presionar para apagar)",
        "pwm_apagado": "PWM APAGADO", "no_activar": "(no se puede activar)", "pres_activar": "(presionar para activar)",
        "titulo_paso": "Válvula de paso (relé 3)",
        "paso_activa": "VÁLVULA DE PASO ACTIVADA", "paso_inactiva": "VÁLVULA DE PASO DESACTIVADA",
        "pres_desactivar": "(presionar para desactivar)", "aviso_paso": "Válvula de paso",
        "falta_paso": "Activar la válvula de paso antes del PWM.",
        "opta": "Opta", "paro": "PARO PRESIONADO",
        "falta_valvula": "Colocar la válvula: el sensor inductivo no la detecta.",
        "falta_presion": "Sensor de presión sin señal: revisar conexión (I5).",
        "esperando_presion": "Esperando la lectura del sensor de presión.",
        "log_sin_presion": "# Se perdió la señal del sensor de presión: se apagan el PWM y la válvula de paso",
        "liberar_paro": "Liberar el paro de emergencia.",
        "no_reposo": "El Opta está en {e}: el PWM de prueba solo se usa en REPOSO.",
        "marco_pwm": "PWM en P1 (cambios en vivo)", "frecuencia": "Frecuencia", "duty": "Duty (% encendida)",
        "apagada": "apagada",
        "marco_ciclos": "Contador de ciclos", "ciclos": "Ciclos", "tiempo": "Tiempo activo",
        "reiniciar": "Reiniciar contador", "nota_ciclos": "Calculado: frecuencia × tiempo con el PWM activo.",
        "marco_grafica": "Señal enviada a la válvula (no es una medición)", "fuente": "Fuente del módulo:",
        "promedio": "Promedio", "periodo": "Periodo", "encendida": "encendida", "senal_apagada": "PWM apagado: 0 V",
        "registro": "Registro", "aviso_pwm": "PWM",
        "log_sin_valvula": "# El sensor dejó de detectar la válvula: se apagan el PWM y la válvula de paso",
        "log_sin_paso": "# La válvula de paso se desactivó: se apaga el PWM",
        "log_desconectado": "# Desconectado", "error_conexion": "No se pudo conectar:\n{e}", "conexion": "Conexión",
        "titulo_presion": "Presión – transductor LFT2000 0-10 bar (I5)",
        "activando_p": "Activando presión…",
        "sin_senal_p": "SIN SEÑAL – revisar lazo",
        "log_usar_p": "# Se activa la lectura de presión (set usar_p 1)",
    },
    "en": {
        "titulo": "Test bench – pressure + sensor + PWM", "idioma": "Language:",
        "ip": "IP:", "puerto": "Port:", "conectar": "Connect", "desconectar": "Disconnect",
        "conectado": "Connected", "desconectado": "Disconnected",
        "sensor": "Inductive sensor (I1)", "sin_conexion": "Not connected", "esperando": "Waiting for Opta data…",
        "detecta": "VALVE DETECTED", "no_detecta": "VALVE NOT DETECTED",
        "pwm_activo": "TEST STARTED", "p1_apagada": "  (0 Hz: P1 off)", "pres_apagar": "(press to turn off)",
        "pwm_apagado": "START TEST", "no_activar": "(cannot be turned on)", "pres_activar": "(press to turn on)",
        "titulo_paso": "Flow shut-off valve (relay 3)",
        "paso_activa": "AIRFLOW VALVE", "paso_inactiva": "AIRFLOW VALVE",
        "pres_desactivar": "(press to turn off)", "aviso_paso": "Shut-off valve",
        "falta_paso": "Turn on the shut-off valve before the PWM.",
        "opta": "Opta", "paro": "E-STOP PRESSED",
        "falta_valvula": "Place the valve: the inductive sensor does not detect it.",
        "falta_presion": "Pressure sensor has no signal: check its wiring (I5).",
        "esperando_presion": "Waiting for the pressure sensor reading.",
        "log_sin_presion": "# The pressure sensor signal was lost: the PWM and the shut-off valve are turned off",
        "liberar_paro": "Release the emergency stop.",
        "no_reposo": "The Opta is in {e}: the test PWM is only used in REPOSO (idle).",
        "marco_pwm": "PWM on P1 (live changes)", "frecuencia": "Frequency", "duty": "Duty (% on)",
        "apagada": "off",
        "marco_ciclos": "Cycle counter", "ciclos": "Cycles", "tiempo": "Time on",
        "reiniciar": "Reset counter", "nota_ciclos": "Calculated: frequency × time with the PWM on.",
        "marco_grafica": "Signal sent to the valve (not a measurement)", "fuente": "Module supply:",
        "promedio": "Average", "periodo": "Period", "encendida": "on", "senal_apagada": "PWM off: 0 V",
        "registro": "Log", "aviso_pwm": "PWM",
        "log_sin_valvula": "# The sensor stopped detecting the valve: the PWM and the shut-off valve are turned off",
        "log_sin_paso": "# The shut-off valve was turned off: the PWM is turned off",
        "log_desconectado": "# Disconnected", "error_conexion": "Could not connect:\n{e}", "conexion": "Connection",
        "titulo_presion": "Pressure – LFT2000 0-10 bar transducer (I5)",
        "activando_p": "Turning on pressure…",
        "sin_senal_p": "NO SIGNAL – check loop",
        "log_usar_p": "# Turning on the pressure reading (set usar_p 1)",
    },
}


class Idioma:
    """Idioma actual de la ventana. Los paneles guardan la función t() y la llaman cada vez que
    dibujan, así que al cambiar `codigo` basta con volver a aplicar los textos."""

    def __init__(self, codigo=IDIOMA_DEFECTO):
        self.codigo = codigo

    def t(self, clave, **kw):
        texto = TEXTOS[self.codigo][clave]
        return texto.format(**kw) if kw else texto

    def motivo(self, motivo):
        """Texto de un motivo (clave, argumentos) que devuelven las reglas de estado.py."""
        clave, kw = motivo
        return self.t(clave, **kw)
