"""Vista del tablero del Buscaminas
 
Esta clase solo dibuja las casillas y da a conocer en cuál se hizo clic.
"""


import tkinter as tk

# Colores de las minas

COLORES = {
    1: "#0000ff", 2: "#008000", 3: "#ff0000", 4: "#000080",
    5: "#800000", 6: "#008080", 7: "#000000", 8: "#808080",
}
CCUBIERTA = "#c0c0c0"
CDESCUBIERTA = "#e6e6e6"
CEXPLOSION = "#ff4040"
CFONDO = "#1e1e1e"



class Tablero(tk.Frame):
    """Cuadrícula de casillas"""
    def __init__(self, padre, filas, columnas, izquierdo, derecho):
        
        """ 
        Se crea la cuadrícula, se pone la ventana, filas, columnas, clic izquierdo y clic derecho
        
            
        Parámetros:
        padre(tk.Frame):  ventana donde se dibuja el tablero.
        filas(int): cantidad de filas.
        columnas(int): cantidad de columnas.
        izquierdo(function): se llama con (fila, columna) al hacer clic izquierdo.
        derecho(function): se llama con (fila, columna) al hacer clic derecho.
        """
        super().__init__(padre, bg=CFONDO)
        self.filas = filas
        self.columnas = columnas
        self.izquierdo = izquierdo
        self.derecho = derecho
        self._celdas = {}       
        self._posiciones = {}   

        for f in range(filas):
            for c in range(columnas):
                celda = tk.Label(
                    self, width=2, height=1,
                    font=("Helvetica", 12, "bold"),
                    relief="raised", bd=3, bg=CCUBIERTA,
                )
                celda.grid(row=f, column=c)

                celda.bind("<Button-1>", self.clic_izquierdo)
                celda.bind("<Button-3>", self.clic_derecho)

                self._celdas[(f, c)] = celda
                self._posiciones[celda] = (f, c)

    def clic_izquierdo(self, evento):
        
        """Busca en qué casilla se hizo clic
            Parámetros:
            evento(tk.Event): el clic; evento.widget es la casilla donde se hizo.
        """
        f, c = self._posiciones[evento.widget]
        self.izquierdo(f, c)

    def clic_derecho(self, evento):
        
        """Busca en qué casilla se hizo clic
           evento(tk.Event): el clic; evento.widget es la casilla donde se hizo.
        """

        f, c = self._posiciones[evento.widget]
        self.derecho(f, c)

    def casilla(self, f, c, datos):
        
        """ 
        Se pinta la casilla dependiendo de su estado en el tablero.
        
        Parámetros:
        f(int): fila de la casilla.
        c(int): columna de la casilla.
        datos(Casilla): la casilla del modelo, con descubierta, tiene_mina,
        minas_vecinas y bandera.
        """
        celda = self._celdas[(f, c)]
        if datos.descubierta:
            if datos.tiene_mina:
                celda.config(text="*", fg="black", bg=CEXPLOSION, relief="sunken")
            elif datos.minas_vecinas > 0:
                celda.config(text=str(datos.minas_vecinas),
                             fg=COLORES[datos.minas_vecinas],
                             bg=CDESCUBIERTA, relief="sunken")
            else:
                celda.config(text="", bg=CDESCUBIERTA, relief="sunken")
        elif datos.bandera:
            celda.config(text="\u2691", fg="red", bg=CCUBIERTA, relief="raised")
        else:
            celda.config(text="", bg=CCUBIERTA, relief="raised")

    def dibujocompleto(self, tablero):
        
        """ 
        Se vuelve a pintar todas las casillas
        
        Parámetros:
        tablero(Tablero): el tablero del motor (motor.modelo), no esta vista.
        """
        for f in range(self.filas):
            for c in range(self.columnas):
                self.casilla(f, c, tablero.casilla(f, c))

    def mostrar_minas(self, tablero):
        
        """ 
        Cuando el jugador pierde se muestra donde estaban todas las minas.
        
        Parámetros:
        tablero(Tablero): el tablero del motor (motor.modelo).
        """
        self.dibujocompleto(tablero)
        for f in range(self.filas):
            for c in range(self.columnas):
                datos = tablero.casilla(f, c)
                celda = self._celdas[(f, c)]
                if datos.tiene_mina and not datos.descubierta and not datos.bandera:
                    celda.config(text="*", fg="black", bg=CDESCUBIERTA, relief="sunken")
                elif datos.bandera and not datos.tiene_mina:
                    celda.config(text="X", fg="red", relief="sunken")