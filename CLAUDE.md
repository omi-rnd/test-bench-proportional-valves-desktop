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
main.py               Punto de entrada (rama feature/prueba-sensor-valvula): prueba paso a paso.
                      Solo arranca banco.app.App
banco/                Paquete de la interfaz, un módulo por componente del banco. Cada componente
                      tiene su estado (dataclass, sin lógica de Tk) y su panel:
  presion.py          Sensor de presión LFT2000 (I5): Presion (ok, motivo, texto en bar y psi) y PanelPresion
  sensor_inductivo.py Detección de la válvula (I1): SensorInductivo y PanelSensorInductivo
  paso.py             Válvula de paso (relé 3): ValvulaPaso y PanelPaso
  pwm.py              PWM en P1: Pwm, ContadorCiclos, calcular_senal, PanelPwm (botón + contador),
                      PanelFrecuencias (deslizadores) y GraficaSenal
  estado.py           EstadoBanco: junta los cuatro; orden de los pasos y reglas de seguridad
  protocolo.py        Lectura de las líneas del Opta (M, P, MANUAL, PASO) y comandos (set, senal, paso)
  app.py              Ventana principal (App): conexión, cola, interpretar líneas, mandar comandos
  comun.py            Lo que no es de un componente: Fuentes, Deslizador, BarraConexion, LineaEstado, Registro
  config.py           Constantes: red, rangos (0-55 Hz, duty 5-95 %), tiempos, colores, BAR_A_PSI
  textos.py           Textos ES / EN (TEXTOS) y clase Idioma (t(), motivo())
pruebas/              Pruebas con unittest (librería estándar): python -m unittest desde la raíz
  test_protocolo.py   Líneas del Opta y comandos                                      (unitarias)
  test_estado.py      Orden de los pasos y seguridad                                  (unitarias)
  test_componentes.py Presión (bar -> psi, textos), sensor, contador, señal PWM      (unitarias)
  test_app.py         Ventana con conexión falsa: líneas del Opta -> comandos (integración;
                      se salta sola sin pantalla)
valvula_paso.py       Botón suelto para la válvula de paso (relé 3). Solo depende de conexion.py
conexion.py           Clase Conexion: TCP + hilo lector + cola. La usan banco/app.py y valvula_paso.py
requirements.txt      Dependencias (hoy ninguna fuera de la librería estándar)
README.md             Documentación para personas (instalación, conexión y uso)
```

Los scripts principales van en la **raíz** del repo. Se ejecutan con `python main.py` (desde la raíz:
`banco/` importa `conexion.py` de ahí).

**Reglas de la estructura modular (`banco/`):**
- **Un módulo por componente.** Un componente nuevo (flujómetro, temperatura) va en su propio módulo con
  su dataclass de estado y su panel; se agrega a `EstadoBanco`, se crea en `App._construir()` y se
  agrega a `App.paneles_estado`. Textos nuevos en los dos idiomas de `textos.py` (hay una prueba que lo
  revisa).
- **Las reglas van en el estado, no en los paneles:** cada componente dice si bloquea (`motivo()`) y
  `EstadoBanco` decide el orden y la seguridad. Los motivos se devuelven como `(clave, argumentos)` y se
  traducen con `Idioma.motivo()`.
- **Los paneles no mandan nada al Opta:** reciben `t()`, las fuentes y las funciones de sus botones;
  tienen `aplicar_idioma()` y `actualizar(estado)`. Los comandos solo salen de `App._comando()`.
- **El formato de las líneas solo está en `protocolo.py`.**
- **Pruebas:** al cambiar reglas, protocolo o componentes, agregar o ajustar su prueba en `pruebas/` y
  correr `python -m unittest` antes del commit. `App` acepta una conexión falsa (`App(conexion=...)`).
- Los módulos de componentes importan tkinter (está en cada máquina que corre la interfaz); sus
  dataclasses no crean ventanas, por eso las pruebas unitarias corren sin pantalla.
- Probado con Python 3.11, 3.12 y 3.13.

## Prueba paso a paso (`main.py`, rama `feature/prueba-sensor-valvula`)

Usa `opta_durabilidad` en REPOSO con los comandos `paso`, `senal` y `set` (líneas `M`, `P`, `MANUAL`,
`PASO`). Ventana en inglés o español (lista desplegable, inglés de inicio). Los pasos se habilitan en orden:

1. **Presión** (LFT2000 en I5 de la expansión): al conectar manda `set usar_p 1` (y lo repite cada 5 s si
   el Opta reporta `usar_p` = 0). Se muestra siempre, en bar y psi. Sin lectura válida no se habilita nada.
2. **Sensor inductivo** (I1): sin detección no se habilita la válvula de paso.
3. **Válvula de paso** (relé 3, `paso 1|0`).
4. **PWM en P1** (`senal 1|0`, a `frec_ciclo` 0–55 Hz y `duty_ciclo` %), en vivo; contador de ciclos
   calculado (frecuencia × tiempo) y gráfica de la señal enviada (no es medición).
5. Si se pierde la presión o la detección de la válvula, se apagan el PWM y luego la válvula de paso
   (hasta ~1 s de retraso, la línea `M` llega a 1 Hz). También con el paro y al cerrar.

Cabe en 1100×800 (presión junto al sensor inductivo, válvula de paso en un renglón).

## Comunicación con el Opta

- TCP, **IP 192.168.10.2, puerto 23** (la PC con IP fija 192.168.10.1/24 en conexión directa).
- Protocolo de texto línea por línea, el mismo que el monitor serie del sketch
  `arduino/opta_durabilidad` del repo de control (el único sketch del banco).
  **Si cambia el formato en el sketch, hay que actualizar `banco/protocolo.py`, y viceversa.**
- Plan a futuro: migrar a **Modbus TCP** (`pymodbus`) cuando el Opta tenga servidor Modbus.

### Interfaz de la prueba de durabilidad (no está en esta rama)

En la rama `feature/prueba-sensor-valvula` se quitó: es el `main.py` del commit `3f71b85` (sin la
presión). Lo de abajo describe esa interfaz y el protocolo completo del sketch.


- Comandos: `i`, `p`, `s`, `k` (retirar leyenda), `reanudar N`, `set <param> <valor>`, `params`,
  `defaults`, `e`, `manual 1|0` y `senal 1|0` (solo REPOSO). Los parámetros solo se aceptan en REPOSO, excepto los
  **en vivo** `duty_on`, `frec_pwm`, `frec_ciclo`, `duty_ciclo`, `ciclo_frec` y `usar_p` (`PARAMS_VIVO`), que se mandan con
  `set` en cualquier estado. Los deslizadores (clase `Deslizador`) mandan como máximo un `set` cada
  150 ms al arrastrar y se actualizan con lo que reporta el Opta sin reenviarlo.
- Frecuencias de prueba: **0–55 Hz en pasos de 1 Hz** (`FREC_MIN_HZ`, `FREC_MAX_HZ`) para `frec_pwm` y
  `frec_ciclo`; **0 Hz = válvula apagada** (el deslizador muestra "0 Hz · apagada").
  La casilla "Ciclo ON/OFF por frecuencia" manda `set ciclo_frec 1|0` (0 = ciclos por t_on/t_off).
- La lista de parámetros (29) no cabe en 800 px: va en un `Canvas` con barra de desplazamiento y los
  botones (Enviar, Leer, Fábrica, Guardar/Cargar) se empacan primero, abajo, para que siempre se vean.
- Líneas: `== <ESTADO>  (detalle)`, `!! LEYENDA: <texto>  -> ...`, `!! FALLA: ...`, `!! NO LISTO: ...`,
  `RESULTADO,<tipo>,<ciclos>,<objetivo>,<causa>`, `P,param,valor,unidad`,
  `M,estado,ciclo,v,i,t,spv,stop,manual,duty_on,frec_pwm,frec_ciclo,paso,ciclo_frec,p` (`p` = presión en bar; el indicador "Presión" la muestra en bar y en psi con `BAR_A_PSI` = 14.5037738) (1 Hz, no se muestra en el registro), `MANUAL,<0|1|2>` (2 = señal digital, comando `senal`; la interfaz de durabilidad la muestra como salida manual encendida), `PASO,<1|0>` (válvula de paso, relé 3),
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
- [x] Pantalla para la **prueba de durabilidad** (probada contra un Opta simulado; en esta rama no está).
- [ ] Probar la interfaz con el Opta real y en la Raspberry Pi 5 (pantalla 1280×800).
- [x] Prueba paso a paso (`main.py`) modular en `banco/` (un módulo por componente) con pruebas en
      `pruebas/` (52); presión probada con el Opta real (10 dic 2026).
- [ ] Escalar a **5 válvulas**: la interfaz debe mostrar N canales (configurables), no uno fijo.
