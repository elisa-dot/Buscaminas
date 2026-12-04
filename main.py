"""Punto de entrada del juego Buscaminas."""


def main() -> None:
    """Abre la ventana principal o indica si falta Tkinter."""

    try:
        from interfaz.aplicacion import Aplicacion
    except ModuleNotFoundError as error:
        if error.name == "tkinter":
            raise SystemExit(
                "Tkinter no está instalado. Instálalo para ejecutar el programa."
            ) from error
        raise

    aplicacion = Aplicacion()
    aplicacion.mainloop()


if __name__ == "__main__":
    main()