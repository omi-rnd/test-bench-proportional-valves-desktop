"""
Conexión TCP con el Opta (sketch opta_durabilidad), usada por main.py.

Un hilo lee del socket y deja cada línea recibida en una cola como ("linea", texto); al cerrarse
la conexión deja ("desconectado", None). La interfaz vacía la cola desde el hilo de Tk.
"""
import socket
import threading


class Conexion:
    """Hilo que lee del socket y deja las líneas en una cola."""

    def __init__(self, cola):
        self.cola = cola
        self.sock = None
        self.activa = False

    def conectar(self, host, puerto):
        self.sock = socket.create_connection((host, puerto), timeout=3)
        self.sock.settimeout(None)
        self.activa = True
        threading.Thread(target=self._leer, daemon=True).start()
        self.enviar("\n")          # algunas versiones registran la conexión hasta recibir algo

    def _leer(self):
        resto = ""
        while self.activa:
            try:
                datos = self.sock.recv(1024)
            except OSError:
                break
            if not datos:
                break
            resto += datos.decode("utf-8", errors="replace")
            *lineas, resto = resto.replace("\r", "").split("\n")
            for l in lineas:
                self.cola.put(("linea", l))
        self.activa = False
        self.cola.put(("desconectado", None))

    def enviar(self, texto):
        if self.sock and self.activa:
            try:
                self.sock.sendall(texto.encode())
            except OSError:
                pass

    def cerrar(self):
        self.activa = False
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock = None
