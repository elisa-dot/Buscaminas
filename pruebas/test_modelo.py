"""Pruebas unitarias del motor del Buscaminas.
"""

import unittest

from motor.minas import minasAleatorias, minasFijas
from motor.modelo import Estado, Juego, Tablero

def juego(filas, columnas, minas, notificar =None):
    return Juego(filas, columnas, len(minas), minasFijas(minas), notificar)
    
class PruebasMinasVecinas(unittest.TestCase):

    def test_cantidad_de_vecinos(self):
        """Prueba para verificar la cantidad de vecinos, esquinas, orillas, centro"""
        tablero = Tablero(3,3,set())
        self.assertEqual(len(tablero.vecinos(0,0)) ,3)
        self.assertEqual(len(tablero.vecinos(0,1)),5)
        self.assertEqual(len(tablero.vecinos(1,1)), 8)

    def test_cantidad_de_minas_vecinas(self):
        """Prueba para verificar la cantidad de minas vecinas"""
        tablero = Tablero(3,3,{(0,0),(2,2)})
        self.assertEqual(tablero.casilla(1,1).minas_vecinas,2)
        self.assertEqual(tablero.casilla(0,1).minas_vecinas,1)
        self.assertEqual(tablero.casilla(0,2).minas_vecinas,0)
    
    def test_expansion_detiene_en_mina(self):
        """Prueba para verificar que la expansion se detiene en minas"""
        j = juego(4,4,{(3,3)})
        descubiertas = j.descubrir(0,0)
        self.assertEqual(len(descubiertas), 15)
    
    def test_expansion_detiene_en_numeros(self):
        """Prueba para verificar que la expansion se detiene en numeros"""
        j = juego(1,5, {(0,4)})
        j.descubrir(0,0)
        self.assertTrue(j.tablero.casilla(0,3).descubierta)
        self.assertFalse(j.tablero.casilla(0,4).descubierta)
    
    def test_numero_no_expande(self):
        """Prueba para verificar que al descubrir una casilla con número, solo se descubre esta"""
        j = juego(3,3,{(0,0)})
        self.assertEqual(j.descubrir(1,1), [(1,1)])

    def test_expansion_no_abre_banderas(self):
        """Prueba para verificar que cuando hay bandera la expansion se detiene"""
        j = juego(3,3,{(2,2)})
        j.alternar_bandera(0,1)
        j.descubrir(0,0)
        self.assertFalse(j.tablero.casilla(0,1).descubierta)

class PruebasBanderas(unittest.TestCase):

    def test_poner_y_quitar_banderas(self):
        """Prueba para comprobar que la bandera se quita y se pone"""
        j = juego(3,3,{(0,0)})
        self.assertTrue(j.alternar_bandera(1,1))
        self.assertEqual(j.minas_restantes,0)
        j.alternar_bandera(1,1)
        self.assertEqual(j.minas_restantes,1)

    def test_casilla_con_bandera_no_se_descubre(self):
        """Prueba para comprobar que la casilla con bandera no se descubre"""
        j = juego(3,3,{(0,0)})
        j.alternar_bandera(0,0)
        self.assertEqual(j.descubrir(0,0),[])
        self.assertEqual(j.estado, Estado.EN_CURSO)
    
    def test_no_bandera_en_casilla_descubierta(self):
        """Prueba para comprobar que no se puede poner banderas en casillas ya descubiertas"""
        j = juego(3,3,{(0,0)})
        j.descubrir(1,1)
        self.assertFalse(j.alternar_bandera(1,1))
    
class PruebasFinDelJuego(unittest.TestCase):

    def test_derrota(self):
        """Prueba para comprobar que ya ha perdido"""
        j = juego(3,3,{(0,0)})
        j.descubrir(0,0)
        self.assertEqual(j.estado, Estado.PERDIDO)

    def test_victoria(self):
        """Prueba para comprobar que ha ganado"""
        j = juego(2,2,{(0,0)})
        j.descubrir(0,1)
        j.descubrir(1,0)
        self.assertEqual(j.estado, Estado.EN_CURSO)
        j.descubrir(1,1)
        self.assertEqual(j.estado, Estado.GANADO)

    def test_bloqueo_tras_derrota(self):
        """Prueba para comprobar que si ya se perdió, no puedas hacer nada"""
        j = juego(3,3,{(0,0)})
        j.descubrir(0,0)
        self.assertEqual(j.descubrir(2,2),[])
        self.assertFalse(j.alternar_bandera(2,2))

    def test_bloqueo_tras_victoria(self):
        """Prueba para comprobar que si ya se ganó, no puedas hacer nada"""
        j = juego(1,2,{(0,0)})
        j.descubrir(0,1)
        self.assertTrue(j.terminado)
        self.assertFalse(j.alternar_bandera(0,0))
    
    def test_fuera_tablero(self):
        """Prueba para mandar error cuando la casilla que se quiere descubrir esta fuera del tablero"""
        j = juego(3,3,{(0,0)})
        with self.assertRaises(IndexError):
            j.descubrir(5,5)
    

if __name__ == "__main__":
    unittest.main()