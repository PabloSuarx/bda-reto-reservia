"""Reto 2 · Ingesta: de Postgres al almacén (MinIO) en formato Parquet.

Ejecuta:  python -m retos.reto2_ingesta
"""
from lib.conexion import buckets, leer, s3, subir_parquet  # noqa: F401


def ingestar() -> None:
    """Copia las tablas `usuarios` y `eventos` a Parquet en el bucket `raw`.

    Debe dejar  raw/usuarios.parquet  y  raw/eventos.parquet,
    con las mismas columnas y filas que las tablas originales.
    """
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    ingestar()
