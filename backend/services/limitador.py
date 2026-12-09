"""Límite de intentos fallidos de login (en memoria, por proceso).

Tras LOGIN_MAX_INTENTOS fallos dentro de la ventana, la combinación IP+correo queda
bloqueada LOGIN_BLOQUEO_MINUTOS. Un acceso correcto reinicia el contador.
Límites conocidos: se pierde al reiniciar la API y no se comparte entre varios procesos.
"""
import threading
import time


class LimitadorLogin:
    def __init__(self, max_intentos: int, bloqueo_segundos: int):
        self.max_intentos = max_intentos
        self.bloqueo_segundos = bloqueo_segundos
        self._fallos: dict[str, list[float]] = {}
        self._bloqueado_hasta: dict[str, float] = {}
        self._lock = threading.Lock()

    def segundos_restantes(self, clave: str) -> int:
        """> 0 si la clave está bloqueada."""
        with self._lock:
            hasta = self._bloqueado_hasta.get(clave)
            if hasta is None:
                return 0
            restante = hasta - time.monotonic()
            if restante <= 0:
                del self._bloqueado_hasta[clave]
                return 0
            return int(restante) + 1

    def registrar_fallo(self, clave: str) -> None:
        ahora = time.monotonic()
        with self._lock:
            if len(self._fallos) > 10_000:  # evita crecimiento sin límite
                self._fallos.clear()
            recientes = [t for t in self._fallos.get(clave, []) if ahora - t < self.bloqueo_segundos]
            recientes.append(ahora)
            if len(recientes) >= self.max_intentos:
                self._bloqueado_hasta[clave] = ahora + self.bloqueo_segundos
                recientes = []
            self._fallos[clave] = recientes

    def registrar_exito(self, clave: str) -> None:
        with self._lock:
            self._fallos.pop(clave, None)
            self._bloqueado_hasta.pop(clave, None)

    def reiniciar(self) -> None:
        with self._lock:
            self._fallos.clear()
            self._bloqueado_hasta.clear()
