"""Eventos usados por el modelo y la vista para comunicarse sin acoplarse."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol, runtime_checkable


@runtime_checkable
class Observador(Protocol):
    """Contrato mínimo para recibir cambios publicados por el modelo."""

    def actualizar(self, evento: "EventoModelo") -> None:
        ...


@dataclass(frozen=True)
class EventoModelo:
    """Describe qué ocurrió y qué datos necesita conocer la vista."""

    tipo: str
    datos: object | None = None


class ModeloObservable:
    """Permite suscribir vistas a los cambios de una clase observada."""

    def __init__(self) -> None:
        self._observadores: list[Observador] = []

    def agregar_observador(self, observador: Observador) -> None:
        """Suscribe una vista una sola vez."""

        if not isinstance(observador, Observador):
            raise TypeError("El observador debe implementar actualizar(evento)")
        if observador not in self._observadores:
            self._observadores.append(observador)

    def quitar_observador(self, observador: Observador) -> None:
        """Retira una vista si estaba suscrita."""

        if observador in self._observadores:
            self._observadores.remove(observador)

    def notificar(self, tipo: str, datos: object | None = None) -> None:
        """Envía un evento a todas las vistas suscritas."""

        evento = EventoModelo(tipo=tipo, datos=datos)

        # Una copia permite que una vista se desuscriba mientras recibe el evento.
        for observador in tuple(self._observadores):
            observador.actualizar(evento)


class AdaptadorEventosMotor:
    """Convierte el callback actual del motor en eventos del patrón Observer."""

    def __init__(self, motor: object, observador: Observador) -> None:
        if not isinstance(observador, Observador):
            raise TypeError("El observador debe implementar actualizar(evento)")
        if not hasattr(motor, "notificar"):
            raise AttributeError("El motor no expone el callback notificar")

        self.motor = motor
        self.observador = observador
        self._callback_original: Callable[..., object] | None = getattr(motor, "notificar", None)
        self.conectado = False

    def conectar(self) -> None:
        """Instala el adaptador sin perder el callback que ya tenía el motor."""

        if self.conectado:
            return

        setattr(self.motor, "notificar", self._recibir_evento)
        self.conectado = True

    def desconectar(self) -> None:
        """Restaura el callback original al retirar la vista."""

        if not self.conectado:
            return

        setattr(self.motor, "notificar", self._callback_original)
        self.conectado = False

    def _recibir_evento(self, tipo: str, **datos: object) -> None:
        evento = EventoModelo(tipo=tipo, datos=datos or None)

        if self._callback_original is not None:
            self._callback_original(tipo, **datos)

        self.observador.actualizar(evento)
