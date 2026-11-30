"""Punto de entrada del programa Buscaminas."""


def main() -> None:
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