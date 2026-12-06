"""Modelo del Buscaminas, no depende de la interfaz.

"""

from enum import Enum
from motor.minas import estrategiaMinas, minasAleatorias

DIRECCIONES = [ (-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]


class Estado(Enum):
    """Estados posibles de una partida"""
    EN_CURSO = "en curso"
    GANADO = "ganado"
    PERDIDO = "perdido"

class Casilla:
    """Una casilla del tablero"""

    def __init__(self):
        """Crea casilla vacía, cerrada y sin bandera"""
        self.tiene_mina = False
        self.descubierta = False
        self.bandera = False
        self.minas_vecinas = 0

class Tablero:
    """Matriz de casillas del juego
    
    Guarda las casillas, coloca las minas recibidas y calcula el número de minas que
    rodean a cada casilla.
    """

    def __init__(self,filas,columnas,minas):
        """Crea el tablero, marca las minas y calcula los números
        
        Args:
            filas: número de filas (mayor a 0)
            columnas: número de columnas (mayor a 0)
            minas: conjunto de tuplas (fila,columna) donde hay minas
            
        Raises:
            ValueError: si las dimensiones son menores a 1
        """
        if filas < 1 or columnas < 1:
            raise ValueError("Tablero no válido")

        self.filas = filas
        self.columnas = columnas
        self.casillas = []

        for _ in range(filas):
            fila = []
            for _ in range(columnas):
                fila.append(Casilla())
            self.casillas.append(fila)

        for f, c in minas:
            self.casillas[f][c].tiene_mina = True
        self.total_minas = len(minas)

        for f in range(filas):
            for c in range(columnas):
                contador = 0
                for vecino_f, vecino_c in self.vecinos(f,c):
                    if self.casillas[vecino_f][vecino_c].tiene_mina:
                        contador += 1
                self.casillas[f][c].minas_vecinas = contador

    def en_rango(self,f,c):
        """Indica si f,c (posicion) está dentro del tablero"""
        return 0 <= f < self.filas and 0<= c < self.columnas

    def casilla(self, f, c):
        """Dervielve la casilla en la posicion (f,c).

        Raises:
            IndexError: si la posición indicada está fuera del tablero
        """
        if not self.en_rango(f,c):
            raise IndexError("Casilla no en el tablero")
        return self.casillas[f][c]

    def vecinos(self, f, c):
        """Devuelve las posiciones de las casillas que rodea la casilla en la 
        posición (f,c).
        """
        resultado = []
        for posicion_f, posicion_c in DIRECCIONES:
            vecino_f,vecino_c = f + posicion_f, c + posicion_c
            if self.en_rango(vecino_f,vecino_c):
                resultado.append((vecino_f,vecino_c))
        return resultado

class Juego:
    """Reglas y estado de una partida de Buscaminas"""
    def __init__(self,filas,columnas,minas,estrategia=None, mensaje=None):
        """Crea una partida nueva

        Args:
            filas: número de filas
            columnas: número de columnas
            minas:cantidad de minas
            estrategia: EstrategiaMinas que decide dónde van las minas.

        Raises:
            TypeError: si `estrategia` no es una estrategiaMinas.
        """
        if estrategia is None:
            estrategia = minasAleatorias()
        
        if not isinstance(estrategia, estrategiaMinas):
            raise TypeError("estrategia no válida")
        
        self.tablero = Tablero(filas,columnas, estrategia.colocar(filas,columnas,minas))
        self.estado = Estado.EN_CURSO
        self.jugadas = 0
        self.notificar = mensaje

    @property
    def terminado(self):
        """True si la partida ya se gan+o o se perdió"""
        return self.estado != Estado.EN_CURSO

    @property
    def banderas_puestas(self):
        """Número de banderas en el tablero"""
        return sum(c.bandera for fila in self.tablero.casillas for c in fila)

    @property
    def minas_restantes(self):
        """Minas sin bandera en el tablero"""
        return self.tablero.total_minas - self.banderas_puestas

    def emitir(self,evento, **datos):
        """Avisa del evento"""
        if self.notificar:
            self.notificar(evento, **datos)


    def descubrir(self,fila, columna):
        """Descubre la casilla en la posicion (fila,columna) aplicando las reglas del juego.

        Args:
            fila: fila de la casilla
            columna: columna de la casilla
        
        Returns:
            Lista de tuplas de las casillas que se abrieron
        
        Raises:
            IndexError:si (fila,columna) está fuera del tablero
        """
        casilla = self.tablero.casilla(fila,columna)

        if self.terminado or casilla.bandera or casilla.descubierta:
            return []

        if self.jugadas == 0:
            self.emitir("Primera jugada")
        self.jugadas += 1

        if casilla.tiene_mina:
            casilla.descubierta = True
            self.estado = Estado.PERDIDO
            self.emitir("Perdiste")
            return [(fila,columna)]
        
        descubiertas = self.expandir(fila,columna)
        self.emitir("Casillas descubiertas", casillas = descubiertas)

        if self.casillas_sin_minas():
            self.estado = Estado.GANADO
            self.emitir("Ganaste")
        return descubiertas

    def expandir(self,fila,columna):
        """Abre la casilla (fila,columna) y las casillas vecinas que esten vacias.

        Returns:
            Lista de tuplas (fila,columna) de las casillas abiertas.
        """
        descubiertas, sin_descubrir = [],[(fila,columna)]

        while sin_descubrir:
            sin_descubrir_f, sin_descubrir_c = sin_descubrir.pop()
            casilla = self.tablero.casillas[sin_descubrir_f][sin_descubrir_c]

            if casilla.descubierta or casilla.bandera or casilla.tiene_mina:
                continue
                
            casilla.descubierta = True
            descubiertas.append((sin_descubrir_f,sin_descubrir_c))

            if casilla.minas_vecinas == 0:
                sin_descubrir.extend(self.tablero.vecinos(sin_descubrir_f,sin_descubrir_c))

        return descubiertas

    def casillas_sin_minas(self):
        """True si todas las casillas con minas, están descubierta"""
        for fila in self.tablero.casillas:
            for casilla in fila:
                if not casilla.tiene_mina and not casilla.descubierta:
                    return False
        return True
    
    def alternar_bandera(self,fila,columna):
        """Si no hay bandera en (fila,columna) la pone, si hay bandera la quita

        Returns:
            True si cambió algo, False si no.

        Raises:
            IndexError: si (fila,columna) está fuera del tablero
        """
        casilla = self.tablero.casilla(fila,columna)
        if self.terminado or casilla.descubierta:
            return False
        
        casilla.bandera = not casilla.bandera
        self.emitir("bandera", fila = fila, columna = columna, puesta = casilla.bandera)

        return True

            
