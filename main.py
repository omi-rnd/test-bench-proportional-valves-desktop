"""
Banco de pruebas de válvulas proporcionales – interfaz principal de la rama
feature/prueba-sensor-valvula: prueba paso a paso.

Los pasos se habilitan en orden:
1. Presión (transductor LFT2000 0-10 bar, 4-20 mA, en I5 de la expansión): se muestra siempre, en bar y
   en psi. Al conectar se manda "set usar_p 1" (en vivo) y se repite cada 5 s si el Opta reporta
   usar_p = 0. Sin lectura válida no se habilita nada más.
2. Sensor inductivo (I1): sin detección de la válvula no se habilita la válvula de paso.
3. Válvula de paso (relé 3, "paso 1|0").
4. PWM en P1 ("senal 1|0": a frec_ciclo 0-55 Hz, duty_ciclo % encendida), con cambios en vivo,
   contador de ciclos (frecuencia x tiempo) y gráfica de la señal enviada (no es una medición).
5. Si se pierde la presión o la detección de la válvula, se apagan el PWM y luego la válvula de paso
   (hasta ~1 s de retraso: la línea M llega una vez por segundo). También con el paro y al cerrar.
Ventana en inglés o español (lista desplegable, inglés de inicio).

Usa el sketch arduino/opta_durabilidad (repo test-bench-proportional-valves-control) en REPOSO.
Con la válvula real, P1 va al módulo MOSFET (P1 da máximo 100 mA; la bobina pide ~200 mA).

El código está en el paquete banco/ (ver banco/__init__.py), un módulo por componente:
    banco/presion.py            sensor de presión (bar y psi)
    banco/sensor_inductivo.py   detección de la válvula
    banco/paso.py               válvula de paso
    banco/pwm.py                PWM en P1: botón, contador, frecuencia / duty y gráfica
    banco/estado.py             orden de los pasos y seguridad (une los cuatro)
    banco/app.py                ventana principal         banco/comun.py   piezas compartidas
    banco/protocolo.py          líneas y comandos del Opta
    banco/config.py, textos.py  constantes y textos ES / EN
    conexion.py                 conexión TCP (la usa también valvula_paso.py)

Pruebas (desde la raíz del repo):
    python -m unittest

Uso:
    python main.py
"""
from banco.app import App

if __name__ == "__main__":
    App().mainloop()
