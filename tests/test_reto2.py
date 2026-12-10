import polars as pl

from lib.conexion import buckets, leer_parquet


def test_buckets():
    assert "raw" in buckets(), "falta el bucket raw"


def test_usuarios_en_raw(usuarios):
    df = leer_parquet("raw", "usuarios.parquet")
    assert df.height == usuarios.height
    assert set(df.columns) == set(usuarios.columns)


def test_eventos_en_raw(eventos):
    df = leer_parquet("raw", "eventos.parquet")
    assert df.height == eventos.height, f"raw tiene {df.height} filas y Postgres {eventos.height}"
    assert set(df.columns) == set(eventos.columns)
