"""Reto 4 · El pipeline completo, de un solo comando.

Ejecuta:  python -m retos.reto4_pipeline
"""
from __future__ import annotations

from datetime import datetime

import polars as pl

from lib.conexion import leer_parquet, subir_parquet, subir_texto  # noqa: F401
from retos.reto2_ingesta import ingestar
from retos.reto3_limpiar import churn_mensual, limpiar  # noqa: F401
from retos.reto5_calidad import comprobar  # noqa: F401


def main(hasta: str | None = None) -> pl.DataFrame:
    """ingesta -> limpieza -> comprobación -> métrica -> informe.

    `hasta` ('AAAA-MM-DD') ignora los eventos desde esa fecha: sirve para reprocesar el histórico.
    Debe dejar en el bucket `clean`: eventos.parquet y churn_mensual.parquet,
    y escribir un informe.md en esta carpeta con la tabla del churn mensual.
    Devuelve la tabla del churn.
    """
    ingestar()
    eventos = leer_parquet("raw", "eventos.parquet")
    usuarios = leer_parquet("raw", "usuarios.parquet")
    if hasta:
        limite = pl.lit(datetime.fromisoformat(hasta)).dt.replace_time_zone("UTC")
        eventos = eventos.filter(pl.col("ts") < limite)
    # TODO: limpiar -> comprobar -> churn_mensual -> guardar en `clean` (créalo) -> informe.md
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    print(main())
