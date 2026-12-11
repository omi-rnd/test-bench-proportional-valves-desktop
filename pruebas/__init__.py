"""
Pruebas de la interfaz (unittest, de la librería estándar: no hay que instalar nada).

Correrlas desde la raíz del repo:
    python -m unittest              todas
    python -m unittest -v           con el nombre de cada prueba
    python -m unittest pruebas.test_estado

    test_protocolo.py     lectura de las líneas del Opta y comandos           (unitarias)
    test_estado.py        orden de los pasos y reglas de seguridad              (unitarias)
    test_componentes.py   presión (bar -> psi), sensor, contador, señal PWM    (unitarias)
    test_app.py           ventana completa con una conexión falsa: líneas del Opta -> comandos que
                          manda (integración; se salta sola si no hay pantalla)
"""
