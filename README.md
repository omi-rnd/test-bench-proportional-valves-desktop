# Banco de pruebas de válvulas proporcionales – Interfaz de escritorio

Aplicación de escritorio para operar el banco de pruebas: se conecta al PLC Arduino Opta por
Ethernet, controla la prueba (Inicio / Pausa / Stop) y registra los datos.

Funciona en **Windows, Linux, Raspberry Pi OS y macOS**.

El firmware del Opta está en el repo
**[test-bench-proportional-valves-control](../test-bench-proportional-valves-control)**
(sketch `arduino/opta_durabilidad`).

## Requisitos

- **Python 3.8 o más reciente.**
- **Tkinter** (viene con Python en la mayoría de los casos):

| Sistema | Tkinter |
|---|---|
| Windows | Incluido con el instalador de python.org |
| macOS | Incluido con el instalador de python.org; con Homebrew: `brew install python-tk` |
| Raspberry Pi OS / Debian / Ubuntu | `sudo apt install python3-tk` |

- No hay paquetes de pip por ahora; `requirements.txt` está listo para cuando se agreguen.

## Instalación

```bash
git clone <url-del-repo> test-bench-proportional-valves-desktop
cd test-bench-proportional-valves-desktop
python -m venv venv
```

Activar el entorno virtual:

- Windows: `venv\Scripts\activate`
- Linux / macOS / Raspberry Pi: `source venv/bin/activate`

```bash
pip install -r requirements.txt
```

## Conexión con el Opta

1. Conectar un cable de red directo entre la PC y el Opta.
2. Poner a la PC una IP fija: **192.168.10.1**, máscara **255.255.255.0**.
   - Windows: Configuración → Red → Ethernet → Editar asignación de IP → Manual.
   - Linux / Raspberry Pi: `sudo ip addr add 192.168.10.1/24 dev eth0`
     (revisar el nombre de la interfaz con `ip a`).
   - macOS: Ajustes del Sistema → Red → Ethernet → Detalles → TCP/IP → Manualmente.
3. Comprobar: `ping 192.168.10.2`.

El Opta debe tener cargado el sketch `opta_durabilidad` (IP 192.168.10.2, puerto 23).

## Uso

Prueba paso a paso (rama `feature/prueba-sensor-valvula`): presión (bar y psi) → sensor inductivo →
válvula de paso → PWM en P1. Cada paso se habilita cuando el anterior está listo:

```bash
python main.py
```

Pruebas automáticas (desde la raíz del repo; no hay que instalar nada):

```bash
python -m unittest        # agregar -v para ver cada prueba
```

Las pruebas de la ventana se saltan solas si no hay pantalla (por ejemplo, por SSH).

La interfaz de la prueba de durabilidad completa (ciclos ON/OFF de una válvula en un slot) no está en
esta rama: es el `main.py` del commit `3f71b85`. Los pasos de abajo son de esa interfaz:

1. **Conectar**: la interfaz lee los parámetros del Opta y los muestra a la derecha.
2. Ajustar los parámetros y presionar **Enviar al Opta** (en REPOSO; durante la prueba solo se
   envían `duty_on`, `frec_pwm`, `frec_ciclo`, `duty_ciclo`, `ciclo_frec` y `usar_p`). La lista se desplaza con
   la barra o la rueda del mouse. **Guardar archivo…** /
   **Cargar archivo…** los guardan en JSON: el Opta vuelve a los valores de fábrica al reiniciarse.
3. **Salida P1 de la válvula** (cambios en vivo, también durante la prueba):
   - **Duty en ON** (1–100 %): ancho de pulso del PWM mientras la válvula está encendida.
   - **Frecuencia PWM** (0–55 Hz): frecuencia de ese PWM. **0 Hz = válvula apagada.**
   - **Ciclo ON/OFF por frecuencia** (0–55 Hz, así van las pruebas; de fábrica 15 Hz): la válvula
     abre y cierra a esa frecuencia (fase ON = `duty_ciclo` %, 50 % de fábrica). Si se desmarca la
     casilla, los ciclos usan `t_on` / `t_off`. En **0 Hz** la válvula se apaga y los ciclos se
     detienen; al subir la frecuencia continúan. Con el ciclo por frecuencia conviene dejar el duty
     en 100 %: el PWM es de la misma frecuencia que el ciclo y un duty menor recortaría cada fase ON.
   - **Salida manual** (solo en REPOSO): deja P1 encendida fija para probar la salida, por ejemplo
     con un LED; se apaga sola con el paro o al iniciar la prueba.
4. **Iniciar**: pide el **nombre del archivo** donde se guardarán los datos; después el Opta
   verifica, espera la válvula, purga y muestra la leyenda
   *Ajuste presión al valor deseado*; al terminar de ajustar, **Retirar leyenda**.
5. **Sensor inductivo**: indica si detecta la válvula (verde = DETECTA). Sin detección no se puede
   iniciar la prueba: colocar la válvula en el slot.
6. Durante la prueba se ven el ciclo, el sensor inductivo, el paro, V / I / T y la presión
   ("—" = medición desactivada). Al terminar o fallar aparece *Cierre suministro neumático*.
7. Los datos se guardan en `logs/<nombre>.csv` (una fila por ciclo registrado, fallas, cambios
   en vivo y resultado). Si el nombre ya existe, se agregan al final. Si se cortó la energía:
   **Reanudar desde ciclo…** (pide el ciclo y el nombre; sugiere el del archivo anterior).

## Válvula de paso

Para activar y desactivar la **válvula de paso** del flujo con un botón, sin la prueba de
durabilidad (no usa el sensor inductivo, P1 ni las frecuencias):

```bash
python valvula_paso.py
```

1. **Conectar** (funciona en cualquier estado del Opta, sin el paro presionado).
2. Presionar el botón: **VÁLVULA DE PASO ACTIVADA** (relé 3 cerrado) / **DESACTIVADA**.
3. El paro de emergencia o cerrar la ventana también la desactivan.

Conexión: el **relé 3 del Opta** enciende la bobina del relé externo que mueve la válvula de paso
(+V de la bobina → relé 3 → bobina → GND, con diodo en la bobina si es de DC). Se usa un relé del
Opta porque P1 (máx. 100 mA) no alcanza para esa bobina.

## Estructura

```
main.py               Interfaz: prueba paso a paso (presión, sensor, válvula de paso, PWM)
banco/                Código de la interfaz, un módulo por componente: presion, sensor_inductivo, paso,
                      pwm; más estado (orden y seguridad), protocolo, app (ventana), comun, config, textos
pruebas/              Pruebas automáticas (unittest)
valvula_paso.py       Botón para activar / desactivar la válvula de paso (relé 3 del Opta)
conexion.py           Conexión TCP con el Opta
requirements.txt      Dependencias de Python
```

## Problemas comunes

| Síntoma | Qué revisar |
|---|---|
| "No se pudo conectar" | Cable de red, IP fija de la PC y `ping 192.168.10.2`. Que el Opta tenga el sketch `opta_durabilidad`. |
| Conecta pero no aparece nada | Presionar **Estado**; el Opta registra la conexión hasta recibir el primer dato. |
| "El sensor inductivo no detecta la válvula" | Colocar la válvula en el slot; el indicador debe ponerse verde (DETECTA). |
| `No module named tkinter` | Instalar Tkinter según la tabla de requisitos. |
