"""Conexiones ya configuradas. No hace falta tocar nada aquí."""
from __future__ import annotations

import io
import json
import os

import boto3
import polars as pl
import psycopg
from botocore.client import Config


def pg() -> psycopg.Connection:
    """Conexión a la base de datos de la aplicación (Postgres)."""
    return psycopg.connect(
        host=os.environ.get("PGHOST", "postgres"),
        user=os.environ.get("PGUSER", "reservia"),
        password=os.environ.get("PGPASSWORD", "reservia"),
        dbname=os.environ.get("PGDATABASE", "reservia"),
        options="-c timezone=UTC",
    )


def leer(sql: str, params=None) -> pl.DataFrame:
    """Ejecuta una consulta y devuelve un DataFrame de polars (jsonb llega como texto)."""
    with pg() as con, con.cursor() as cur:
        cur.execute(sql, params)
        columnas = [d.name for d in cur.description]
        filas = [
            [json.dumps(v) if isinstance(v, (dict, list)) else v for v in fila]
            for fila in cur.fetchall()
        ]
    return pl.DataFrame(filas, schema=columnas, orient="row", infer_schema_length=None)


def s3():
    """Cliente S3 apuntando a MinIO."""
    return boto3.client(
        "s3",
        endpoint_url=os.environ.get("S3_ENDPOINT", "http://almacen:9000"),
        aws_access_key_id=os.environ.get("S3_KEY", "reservia"),
        aws_secret_access_key=os.environ.get("S3_SECRET", "reservia-secreto"),
        region_name="us-east-1",
        config=Config(signature_version="s3v4"),
    )


def subir_parquet(df: pl.DataFrame, bucket: str, clave: str) -> None:
    buffer = io.BytesIO()
    df.write_parquet(buffer)
    s3().put_object(Bucket=bucket, Key=clave, Body=buffer.getvalue())


def leer_parquet(bucket: str, clave: str) -> pl.DataFrame:
    cuerpo = s3().get_object(Bucket=bucket, Key=clave)["Body"].read()
    return pl.read_parquet(io.BytesIO(cuerpo))


def subir_texto(texto: str, bucket: str, clave: str) -> None:
    s3().put_object(Bucket=bucket, Key=clave, Body=texto.encode())


def buckets() -> list[str]:
    return [b["Name"] for b in s3().list_buckets()["Buckets"]]
