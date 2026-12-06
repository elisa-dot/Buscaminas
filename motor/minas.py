""" Colocación de minas con patron Strategy (distintas formas de colocar las minas) 

El Juego no decide donde van las minas, se lo pide a una estrategia:
en las pruebas se usa MinasFijas y en el juego real MinasAleatorias
"""
import random
from abc import ABC, abstractmethod

class estrategiaMinas(ABC):
    @abstractmethod
    def colocar(self, filas, columnas, cantidad):
        """Decide en qué casillas van las minas.
        
        Args:
            filas: número de filas en el tablero
            columnas: número de columnas en el tablero
        
        Returns:
            conjunto de tuplas con las posiciones de las minas
        """

class minasAleatorias(estrategiaMinas):
    """Coloca las minas en posciiones aleatorias (sin repetir casillas), para el juego"""

    def __init__(self, valor_inicial=None):
        """Crea la estrategia con su propio generador de números aleatorios"""
        self._rdm = random.Random(valor_inicial)

    def colocar(self, filas, columnas, cantidad):
        """Elige las posiciones de la minas solicitadas (cantidad)

        Args:
            filas: número de filas del tablero
            columnas: númerod e columnas del tablero
            cantidad: las minas que se quieren colocar

        Returns:
            conjunto de tuplas (filas,columnas)
        
        Raises:
            ValueError: si la cantidad de minas excede los lugares del tablero
        """
        if cantidad >= filas * columnas:
            raise ValueError("La cantidad de minas excede el tamaño del tablero")
        
        posiciones_tablero = []

        for f in range(filas):
            for c in range(columnas):
                posiciones_tablero.append((f,c))

        return set(self._rdm.sample(posiciones_tablero,cantidad))

class minasFijas(estrategiaMinas):
    """Coloca las minas en posiciones predeterminadas, para las pruebas"""

    def __init__(self, posiciones):
        """Guarda las posiciones de las minas"""
        self._posiciones = set(posiciones)

    def colocar(self, filas, columnas, cantidad=None):
        """Devuelve las posiciones guardadas.

        Args:
            filas: número de filas del tablero
            columnas: número de columnas del tablero

        Returns:
            conjunto de tuplas (filas,columnas) 

        Raises:
            ValueError:si alguna posición no esta en el tablero.
        """
        for f, c in self._posiciones:
            if not (0 <= f < filas and 0 <= c < columnas):
                raise ValueError("Mina fuera del tablero")
        return set(self._posiciones)
    


