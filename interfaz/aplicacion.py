"""Ventana principal del Buscaminas
 
Se ve el tablero, el menú de nivel, el contador de minas y el temporizador.
Los clics se mandan al controlador, que se los pasa al motor del juego, y el
motor avisa de los cambios con el método evento para redibujar la pantalla.
"""

import tkinter as tk
from tkinter import ttk

from controlador import Controlador, FabricaNiveles
from motor.modelo import Juego
from interfaz.tablero import Tablero
from motor.eventos import AdaptadorEventosMotor

FONDO = "#1e1e1e"
TEXTO = "white"


class Aplicacion(tk.Tk):
    """ Es la ventana principal"""
    def __init__(self):
        """ Se crea la ventana con su barra superior y se va a empezar la partida."""
        super().__init__()
        self.configure(bg=FONDO)                       
        barra = tk.Frame(self, bg=FONDO)

        self.etiqueta_tiempo = tk.Label(barra, text="Tiempo: 0", width=10, bg=FONDO, fg=TEXTO)
        self.etiqueta_minas = tk.Label(barra, text="Minas: 0", width=10, bg=FONDO, fg=TEXTO)

        self.etiqueta_estado = tk.Label(self, text="", font=("Helvetica", 14, "bold"), bg=FONDO)

        self.marco = tk.Frame(self, bg=FONDO)
        self.title("Buscaminas")
        self.resizable(False, False)

        self.controlador = Controlador(None)
        self.juego = None
        self.vista = None
        self.temporizador = None
        self.tiempo = 0

        self.claves = {}
        for clave in FabricaNiveles.disponibles():
            nombre = FabricaNiveles.crear(clave).nombre
            self.claves[nombre] = clave

        barra = tk.Frame(self)
        barra.pack(fill="x", padx=6, pady=6)

        self.nivel = tk.StringVar(value="Fácil")
        nivelmenu = ttk.Combobox(barra, textvariable=self.nivel,
                                 values=list(self.claves), state="readonly", width=8)
        nivelmenu.pack(side="left")
        nivelmenu.bind("<<ComboboxSelected>>", self.cambio_de_nivel)

        boton = tk.Button(barra, text="Nueva partida", command=self.nueva_partida)
        boton.pack(side="left", padx=6)

        self.etiqueta_tiempo = tk.Label(barra, text="Tiempo: 0", width=10)
        self.etiqueta_tiempo.pack(side="right")
        self.etiqueta_minas = tk.Label(barra, text="Minas: 0", width=10)
        self.etiqueta_minas.pack(side="right")

        self.etiqueta_estado = tk.Label(self, text="", font=("Helvetica", 11, "bold"))
        self.etiqueta_estado.pack()

        self.marco = tk.Frame(self)
        self.marco.pack(padx=6, pady=6)

        self.nueva_partida()

    def cambio_de_nivel(self, evento):
        """ 
        Se llama al elegir un nivel en el menú; se empieza una partida nueva.
        
        Parámetros:
        evento(tk.Event): aviso de Tkinter; no se usa.
    
        """
        self.nueva_partida()

    def nueva_partida(self):
        
        self.detener_temporizador()
        self.tiempo = 0
        self.etiqueta_tiempo.config(text="Tiempo: 0")
        self.etiqueta_estado.config(text="")

        clave = self.claves[self.nivel.get()]
        configuracion = self.controlador.iniciar_partida(clave)
        self.juego = Juego(configuracion.filas, configuracion.columnas,
                           configuracion.minas)
        self.conexion = AdaptadorEventosMotor(self.juego, self)
        self.conexion.conectar()
        self.controlador.motor = self.juego

        if self.vista is not None:
            self.vista.destroy()
        self.vista = Tablero(self.marco, configuracion.filas, configuracion.columnas,
                             self.al_izquierdo, self.al_derecho)
        self.vista.pack()
        self.actualizarminas()

    def al_izquierdo(self, fila, columna):
        """
        Clic izquierdo para abrir la casilla.
        
        Parámetros:
        fila(int): fila donde se hizo clic.
        columna(int): columna donde se hizo clic.

        """
        self.controlador.abrir_casilla(fila, columna)

    def al_derecho(self, fila, columna):
        """
        Clic derecho para poner o quitar una bandera.
        
        Parámetros:
        fila(int): fila donde se hizo clic.
        columna(int): columna donde se hizo clic.
        """
        self.controlador.alternar_bandera(fila, columna)
        
    def actualizar(self, evento):
        """
        Observador: recibe cada EventoModelo que publica el motor.

        Parámetros:
        evento(EventoModelo): tiene tipo (str) y datos (dict o None).
        """
        datos = evento.datos or {}
        self.evento(evento.tipo, **datos)

    def evento(self, evento, casillas=None, fila=None, columna=None, puesta=None):
        """ 
        Se ven los avisos del juego y se actualiza.
            
        Parámetros:
        evento(str): "Primera jugada", "Casillas descubiertas", "bandera",
        "Perdiste" o "Ganaste".
        casillas(list): posiciones (fila, columna) abiertas; solo en
        "Casillas descubiertas".
        fila(int): fila de la bandera; solo en "bandera".
        columna(int): columna de la bandera; solo en "bandera".
        puesta(bool): True si se puso la bandera y False si se quitó; solo en
        "bandera".
        
        """
        if evento == "Primera jugada":
            self.iniciar_temporizador()
        elif evento == "Casillas descubiertas":
            for f, c in casillas:
                self.vista.casilla(f, c, self.juego.tablero.casilla(f, c))
        elif evento == "bandera":
            self.vista.casilla(fila, columna, self.juego.tablero.casilla(fila, columna))
            self.actualizarminas()
        elif evento == "Perdiste":
            self.detener_temporizador()
            self.vista.mostrar_minas(self.juego.tablero)
            self.etiqueta_estado.config(text="¡Perdiste!", fg="red")
        elif evento == "Ganaste":
            self.detener_temporizador()
            self.etiqueta_estado.config(text="¡Ganaste!", fg="green")

    def iniciar_temporizador(self):
        """ Se empiezan a contar los segundos con la primera jugada."""
        self.tiempo = 0
        self.temporizador = self.after(1000, self.contar)

    def contar(self):
        self.tiempo += 1
        self.etiqueta_tiempo.config(text="Tiempo: " + str(self.tiempo))
        self.temporizador = self.after(1000, self.contar)

    def detener_temporizador(self):
        """Se cancela el conteo cuando el jugador gana, pierde o empueza otra partida."""
        if self.temporizador is not None:
            self.after_cancel(self.temporizador)
            self.temporizador = None

    def actualizarminas(self):
        """Muestra cuántas minas faltan por marcar"""
        self.etiqueta_minas.config(text="Minas: " + str(self.juego.minas_restantes))