"""Reto 1 · Conoce la base de datos.

Ejecuta:  python -m retos.reto1_explorar
Cuando tengas las respuestas, rellena respuestas.json.
"""
from lib.conexion import leer


def main() -> None:
    # Punto de partida: qué tablas hay.
    print(leer("select table_name from information_schema.tables where table_schema = 'public'"))
    # TODO: explora. leer("select ...") te devuelve un DataFrame de polars.


if __name__ == "__main__":
    main()
