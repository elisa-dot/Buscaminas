"""Coordina las acciones de la vista con el motor del juego."""

from __future__ import annotations

from typing import Protocol

from .niveles import ConfiguracionNivel, FabricaNiveles


class MotorBuscaminas(Protocol):
    """Operaciones mínimas que necesita el Controller del motor."""

    def abrir(self, fila: int, columna: int) -> object: ...

    def alternar_bandera(self, fila: int, columna: int) -> object: ...

    def partida_terminada(self) -> bool: ...


class Controlador:
    """Recibe acciones de la vista y las delega al motor.

    Las reglas del juego permanecen en el modelo; el Controller solo
    selecciona niveles y traduce las acciones del usuario.
    """

    def __init__(
        self,
        motor,
        fabrica: type[FabricaNiveles] = FabricaNiveles,
    ) -> None:
        self.motor = motor
        self.fabrica = fabrica
        self.nivel_actual: ConfiguracionNivel | None = None

    def iniciar_partida(self, nivel: str) -> ConfiguracionNivel:
        """Obtiene el nivel y crea una partida con su configuración."""

        configuracion = self.fabrica.crear(nivel)
        self.nivel_actual = configuracion

        # Se admiten varios nombres por compatibilidad con la API integrada.
        metodo = getattr(self.motor, "iniciar", None)
        if metodo is not None:
            metodo(configuracion.filas, configuracion.columnas, configuracion.minas)
        else:
            metodo_nuevo = getattr(self.motor, "nueva_partida", None)
            if metodo_nuevo is not None:
                metodo_nuevo(configuracion.filas, configuracion.columnas, configuracion.minas)

        return configuracion

    def abrir_casilla(self, fila: int, columna: int) -> object:
        """Pide al motor que descubra una casilla si la partida continúa."""

        if self._partida_terminada():
            return None

        metodo = getattr(self.motor, "abrir", None) or getattr(self.motor, "descubrir", None)
        if metodo is not None:
            return metodo(fila, columna)

        metodo_casilla = getattr(self.motor, "descubrir_casilla", None)
        if metodo_casilla is not None:
            return metodo_casilla(fila, columna)

        raise AttributeError("El motor no ofrece una operación para abrir casillas")

    def alternar_bandera(self, fila: int, columna: int) -> object:
        """Coloca o retira una bandera mediante el motor."""

        if self._partida_terminada():
            return None

        metodo = getattr(self.motor, "alternar_bandera", None)
        if metodo is not None:
            return metodo(fila, columna)

        metodo_bandera = getattr(self.motor, "poner_quitar_bandera", None)
        if metodo_bandera is not None:
            return metodo_bandera(fila, columna)

        raise AttributeError("El motor no ofrece una operación para alternar banderas")

    def _partida_terminada(self) -> bool:
        """Consulta el estado final sin repetir las reglas del modelo."""

        metodo = getattr(self.motor, "partida_terminada", None)
        if metodo is not None:
            return bool(metodo())
        return bool(getattr(self.motor, "terminado", False))


