"""Reto 3 · Datos fiables y una métrica.

Las dos funciones reciben DataFrames con las mismas columnas que las tablas
(`eventos`: id, usuario_id, tipo, ts, payload; `usuarios`: id, email, plan, alta).
Escribe tu definición de las decisiones que tomes en DEFINICION.md.
"""
import polars as pl


def limpiar(eventos: pl.DataFrame, usuarios: pl.DataFrame) -> pl.DataFrame:
    """Devuelve los eventos en los que se puede confiar para calcular la métrica."""
    raise NotImplementedError("TODO")


def churn_mensual(eventos: pl.DataFrame, usuarios: pl.DataFrame) -> pl.DataFrame:
    """Recibe eventos YA limpios. Devuelve una fila por mes con las columnas:

    mes (texto 'AAAA-MM'), base (int), bajas (int), tasa (float, bajas/base)
    """
    raise NotImplementedError("TODO")
