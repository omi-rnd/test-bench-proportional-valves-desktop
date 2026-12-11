"""
Interfaz de escritorio del banco de pruebas: prueba paso a paso
(presión -> sensor inductivo -> válvula de paso -> PWM en P1).

Un módulo por componente del banco, cada uno con su estado (sin Tk) y su panel:
    presion.py            Sensor de presión LFT2000 (I5 de la expansión), en bar y psi
    sensor_inductivo.py   Sensor inductivo Balluff (I1 del Opta): detección de la válvula
    paso.py               Válvula de paso (relé 3 del Opta)
    pwm.py                Señal de prueba en P1: botón, contador de ciclos, frecuencia / duty y gráfica

Y lo que los une:
    estado.py             EstadoBanco: junta los cuatro componentes y aplica el orden y la seguridad
    protocolo.py          Lectura de las líneas del Opta (M, P, MANUAL, PASO) y comandos
    app.py                Ventana principal: conexión, recepción y comandos al Opta
    comun.py              Piezas de la ventana que no son de un componente (fuentes, deslizador,
                          barra de conexión, línea de estado, registro)
    config.py             Constantes        textos.py     Textos en español e inglés

Pruebas en pruebas/ (python -m unittest, desde la raíz del repo).
"""
