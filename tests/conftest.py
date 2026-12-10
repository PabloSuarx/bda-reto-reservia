import polars as pl
import pytest

from lib.conexion import leer

FRONTERA = "2026-12-01"


@pytest.fixture(scope="session")
def usuarios():
    return leer("select * from usuarios order by id")


@pytest.fixture(scope="session")
def eventos():
    return leer("select * from eventos order by id")


@pytest.fixture(scope="session")
def version_nueva_publicada(eventos):
    return eventos.height > antes_de_diciembre(eventos).height


def antes_de_diciembre(eventos):
    from datetime import datetime
    return eventos.filter(pl.col("ts") < pl.lit(datetime(2026, 12, 1)).dt.replace_time_zone("UTC"))


def limpieza_de_referencia(eventos, usuarios):
    """Limpieza mínima de los propios tests (independiente de la tuya)."""
    qa = usuarios.filter(pl.col("email").str.ends_with("@reservia.test"))["id"]
    return (
        eventos.filter(~pl.col("usuario_id").is_in(qa))
        .with_columns(pl.col("payload").str.json_path_match("$.event_id").alias("event_id"))
        .unique(subset="event_id", keep="first", maintain_order=True)
    )
