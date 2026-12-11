"""Constantes de la interfaz: red, rangos, tiempos y colores."""

# ---------- Conexión con el Opta ----------
IP_DEFECTO = "192.168.10.2"
PUERTO_DEFECTO = 23

# ---------- Rangos ----------
FREC_MIN_HZ, FREC_MAX_HZ = 0, 55     # frecuencias de las pruebas (0 Hz = válvula apagada)
DUTY_MIN, DUTY_MAX = 5, 95           # duty_ciclo que acepta el sketch (%)
BAR_A_PSI = 14.5037738               # 1 bar = 100 000 Pa; 1 psi = 6894.757 Pa

# ---------- Tiempos ----------
CICLO_COLA_MS = 50                   # cada cuánto se leen las líneas recibidas
ENVIO_DESLIZADOR_MS = 150            # al arrastrar un deslizador, máximo un "set" cada 150 ms
REINTENTO_USAR_P_S = 5.0             # si el Opta sigue con usar_p = 0, volver a pedirlo cada 5 s

# ---------- Gráfica de la señal ----------
V_FUENTE_DEFECTO = 12.0              # voltaje de la fuente del módulo MOSFET
PERIODOS_GRAFICA = 3

# ---------- Ventana ----------
GEOMETRIA = "1100x800"
TAM_MINIMO = (900, 700)
LINEAS_REGISTRO_MAX = 2000           # al pasar de esto se borran las 500 más viejas

# ---------- Colores ----------
GRIS_SIN_CONEXION = "#B0B0B0"
GRIS = "#7F7F7F"
GRIS_TEXTO = "#595959"
VERDE = "#2E8B57"
VERDE_PRESIONADO = "#277A4C"
AZUL = "#3A7BD5"
AZUL_PRESIONADO = "#2F66B3"
AZUL_PRESION = "#1F4E79"
ROJO = "#B00020"
NARANJA = "#E07B00"
