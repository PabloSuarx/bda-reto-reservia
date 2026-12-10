"""Challenge 4 · The full pipeline, with one command.

Run:  python -m challenges.challenge4_pipeline
"""
from __future__ import annotations

from datetime import datetime

import polars as pl

from challenges.challenge2_ingest import ingest
from challenges.challenge3_clean import clean, monthly_churn  # noqa: F401
from challenges.challenge5_quality import check  # noqa: F401
from lib.connection import read_parquet, upload_parquet, upload_text  # noqa: F401


def main(until: str | None = None) -> pl.DataFrame:
    """ingest -> clean -> check -> metric -> report.

    `until` ('YYYY-MM-DD') ignores the events from that date on: use it to process the history again.
    It must write to the bucket `clean`: events.parquet and monthly_churn.parquet,
    and write report.md in this folder with the monthly churn table.
    Returns the churn table.
    """
    ingest()
    events = read_parquet("raw", "events.parquet")
    users = read_parquet("raw", "users.parquet")
    if until:
        limit = pl.lit(datetime.fromisoformat(until)).dt.replace_time_zone("UTC")
        events = events.filter(pl.col("ts") < limit)
    # TODO: clean -> check -> monthly_churn -> save to `clean` (create it) -> report.md
    raise NotImplementedError("TODO")


if __name__ == "__main__":
    print(main())
