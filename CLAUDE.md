# Banco de pruebas de válvulas proporcionales – Interfaz de escritorio

Aplicación de escritorio para operar el banco de pruebas: se conecta al PLC Arduino Opta
por Ethernet, controla la prueba (Inicio/Pausa/Stop) y registra los datos.
Idioma de trabajo: **español** (código, comentarios e interfaz).

El firmware del Opta vive en el repo hermano **`test-bench-proportional-valves-control`**.
Este repo solo contiene el software de la PC.

## Plataformas

Debe funcionar igual en **Windows, Linux, Raspberry Pi OS y macOS**.

- Python 3 + **Tkinter** (librería estándar). Nada específico de un sistema operativo:
  rutas con `os.path`/`pathlib`, fuentes genéricas de Tk (`TkFixedFont`, `TkDefaultFont`),
  sin llamadas a `cmd`, PowerShell ni rutas tipo `C:\`.
- Dependencias en `requirements.txt` (hoy solo librería estándar). Cualquier paquete nuevo
  se agrega ahí y debe tener soporte en las cuatro plataformas (incluida ARM de Raspberry Pi).
- tkinter: incluido en Windows y en el instalador de python.org para macOS;
  `sudo apt install python3-tk` en Debian/Ubuntu/Raspberry Pi OS; `brew install python-tk` en macOS con Homebrew.
- Equipo destino del banco: **Raspberry Pi 5 8 GB** con pantalla táctil EDATEC 10.1"
  (1280×800). La interfaz debe verse bien a esa resolución y usarse con el dedo
  (botones grandes).

## Estructura

```
main.py               Script PRINCIPAL: interfaz de la prueba de durabilidad (sketch
                      arduino/opta_durabilidad): estados, leyendas, salida P1 en vivo (duty y
                      frecuencias), sensor inductivo (detecta / no detecta), parámetros (JSON),
                      monitor y CSV por prueba en logs/
conexion.py           Clase Conexion: TCP + hilo lector + cola (separada para no bloquear la
                      ventana y para cambiarla sola si se migra a Modbus TCP)
requirements.txt      Dependencias (hoy ninguna fuera de la librería estándar)
README.md             Documentación para personas (instalación, conexión y uso)
```

Los scripts principales van en la **raíz** del repo. Se ejecutan con `python main.py`.

## Comunicación con el Opta

- TCP, **IP 192.168.10.2, puerto 23** (la PC con IP fija 192.168.10.1/24 en conexión directa).
- Protocolo de texto línea por línea, el mismo que el monitor serie del sketch
  `arduino/opta_durabilidad` del repo de control (el único sketch del banco).
  **Si cambia el formato en el sketch, hay que actualizar las expresiones regulares de `main.py`,
  y viceversa.**
- Plan a futuro: migrar a **Modbus TCP** (`pymodbus`) cuando el Opta tenga servidor Modbus.

### Protocolo de `main.py` (sketch `arduino/opta_durabilidad`)

- Comandos: `i`, `p`, `s`, `k` (retirar leyenda), `reanudar N`, `set <param> <valor>`, `params`,
  `defaults`, `e`, `manual 1|0` (solo REPOSO). Los parámetros solo se aceptan en REPOSO, excepto los
  **en vivo** `duty_on`, `frec_pwm`, `frec_ciclo` y `duty_ciclo` (`PARAMS_VIVO`), que se mandan con
  `set` en cualquier estado. Los deslizadores (clase `Deslizador`) mandan como máximo un `set` cada
  150 ms al arrastrar y se actualizan con lo que reporta el Opta sin reenviarlo.
- Frecuencias de prueba: **15–55 Hz** (`FREC_MIN_HZ`, `FREC_MAX_HZ`) para `frec_pwm` y `frec_ciclo`.
  La casilla "Ciclo ON/OFF por frecuencia" manda `frec_ciclo` = deslizador o 0 (= ciclos por t_on/t_off).
- Líneas: `== <ESTADO>  (detalle)`, `!! LEYENDA: <texto>  -> ...`, `!! FALLA: ...`, `!! NO LISTO: ...`,
  `RESULTADO,<tipo>,<ciclos>,<objetivo>,<causa>`, `P,param,valor,unidad`,
  `M,estado,ciclo,v,i,t,spv,stop,manual,duty_on,frec_pwm,frec_ciclo` (1 Hz, no se muestra en el registro), `MANUAL,<1|0>`,
  `D,ciclo,v_on,i_on,i_on_min,i_on_max,v_off,i_off,t` y `D0,...` (verificación inicial).
- Sensor inductivo: solo detecta / no detecta (campo `spv` de la línea M). Sin detección el botón
  Iniciar avisa y no manda `i`; el Opta además espera en NO LISTO.
- Estados: REPOSO, VERIFICACION, FALLA DE VERIFICACION, NO LISTO, PURGA, AJUSTE DE PRESION,
  CORRIENDO, PAUSA, CIERRE NEUMATICO.
- El Opta no guarda nada: la PC guarda el CSV de cada prueba y los parámetros en JSON. Al presionar
  Iniciar (o "Reanudar desde ciclo…") se pide el nombre del archivo (`logs/<nombre>.csv`); si ya
  existe se agrega al final. Una fila por línea D / falla / resultado / cambio en vivo (`CAMBIO`), con `flush`.
  Si la prueba se inicia con el botón B1 del tablero, el nombre es automático (`durabilidad_<fecha>`).
  Tras un corte de energía se reanuda con "Reanudar desde ciclo…" (último ciclo D registrado).

## Pendientes

- [ ] Probar la interfaz en la Raspberry Pi 5 con la pantalla EDATEC y en macOS.
- [x] PWM de la válvula en la interfaz (duty y frecuencias en vivo).
- [ ] Agregar flujo y temperatura de la bobina cuando estén en el Opta.
- [ ] Curva PWM → flujo: gráfica en la interfaz y exportación a CSV.
- [x] Pantalla para la **prueba de durabilidad**: `main.py` (probada contra un Opta simulado).
- [ ] Probar `main.py` con el Opta real y en la Raspberry Pi 5 (pantalla 1280×800).
- [ ] Escalar a **5 válvulas**: la interfaz debe mostrar N canales (configurables), no uno fijo.
