"""Ready-made connections. You do not need to change this file."""
from __future__ import annotations

import io
import json
import os

import boto3
import polars as pl
import psycopg
from botocore.client import Config


def pg() -> psycopg.Connection:
    """Connection to the application database (Postgres)."""
    return psycopg.connect(
        host=os.environ.get("PGHOST", "postgres"),
        user=os.environ.get("PGUSER", "reservia"),
        password=os.environ.get("PGPASSWORD", "reservia"),
        dbname=os.environ.get("PGDATABASE", "reservia"),
        options="-c timezone=UTC",
    )


def query(sql: str, params=None) -> pl.DataFrame:
    """Run a query and return a polars DataFrame (jsonb comes back as text)."""
    with pg() as con, con.cursor() as cur:
        cur.execute(sql, params)
        columns = [d.name for d in cur.description]
        rows = [
            [json.dumps(v) if isinstance(v, (dict, list)) else v for v in row]
            for row in cur.fetchall()
        ]
    return pl.DataFrame(rows, schema=columns, orient="row", infer_schema_length=None)


def s3():
    """S3 client for the object storage."""
    return boto3.client(
        "s3",
        endpoint_url=os.environ.get("S3_ENDPOINT", "http://storage:9000"),
        aws_access_key_id=os.environ.get("S3_KEY", "reservia"),
        aws_secret_access_key=os.environ.get("S3_SECRET", "reservia-secret"),
        region_name="us-east-1",
        config=Config(signature_version="s3v4"),
    )


def upload_parquet(df: pl.DataFrame, bucket: str, key: str) -> None:
    buffer = io.BytesIO()
    df.write_parquet(buffer)
    s3().put_object(Bucket=bucket, Key=key, Body=buffer.getvalue())


def read_parquet(bucket: str, key: str) -> pl.DataFrame:
    body = s3().get_object(Bucket=bucket, Key=key)["Body"].read()
    return pl.read_parquet(io.BytesIO(body))


def upload_text(text: str, bucket: str, key: str) -> None:
    s3().put_object(Bucket=bucket, Key=key, Body=text.encode())


def buckets() -> list[str]:
    return [b["Name"] for b in s3().list_buckets()["Buckets"]]
