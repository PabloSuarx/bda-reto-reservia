from datetime import datetime

import polars as pl
import pytest

from lib.connection import query


@pytest.fixture(scope="session")
def users():
    return query("select * from users order by id")


@pytest.fixture(scope="session")
def events():
    return query("select * from events order by id")


@pytest.fixture(scope="session")
def new_version_released(events):
    return events.height > before_december(events).height


def before_december(events):
    return events.filter(pl.col("ts") < pl.lit(datetime(2026, 12, 1)).dt.replace_time_zone("UTC"))


def reference_clean(events, users):
    """Minimal cleaning done by the tests (independent from yours)."""
    qa = users.filter(pl.col("email").str.ends_with("@reservia.test"))["id"]
    return (
        events.filter(~pl.col("user_id").is_in(qa))
        .with_columns(pl.col("payload").str.json_path_match("$.event_id").alias("event_id"))
        .unique(subset="event_id", keep="first", maintain_order=True)
    )
