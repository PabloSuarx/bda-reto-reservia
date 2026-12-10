import pytest

from challenges.challenge2_ingest import ingest
from lib.connection import buckets, read_parquet


@pytest.fixture(scope="module", autouse=True)
def run_ingest():
    ingest()  # run it two times: it must not fail the second time
    ingest()


def test_bucket():
    assert "raw" in buckets(), "the bucket raw does not exist"


def test_users_in_raw(users):
    df = read_parquet("raw", "users.parquet")
    assert df.height == users.height
    assert set(df.columns) == set(users.columns)


def test_events_in_raw(events):
    df = read_parquet("raw", "events.parquet")
    assert df.height == events.height, f"raw has {df.height} rows and Postgres has {events.height}"
    assert set(df.columns) == set(events.columns)
