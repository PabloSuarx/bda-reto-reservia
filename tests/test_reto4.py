import pathlib

import pytest

from lib.conexion import buckets, leer_parquet
from retos.reto4_pipeline import main


def test_pipeline_historico():
    tabla = main(hasta="2026-12-01")
    assert tabla["mes"].to_list() == ["2026-09", "2026-10", "2026-11"]
    assert {"raw", "clean"} <= set(buckets())
    assert leer_parquet("clean", "churn_mensual.parquet").height == 3
    assert leer_parquet("clean", "eventos.parquet").height > 0
    informe = pathlib.Path("informe.md")
    assert informe.exists() and "2026-10" in informe.read_text()
