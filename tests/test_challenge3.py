import polars as pl
import pytest

from challenges.challenge3_clean import clean, monthly_churn
from tests.conftest import before_december

# expected (base, churned) per month, with the definition in the README
EXPECTED = {"2026-09": (1749, 65), "2026-10": (1762, 71), "2026-11": (1762, 80)}


@pytest.fixture(scope="module")
def data(events, users):
    return before_december(events), users


def test_clean_removes_duplicates_and_test_accounts(data):
    events, users = data
    result = clean(events, users)
    assert result.height < events.height
    ids = result["payload"].str.json_path_match("$.event_id")
    assert ids.n_unique() == result.height, "there are still duplicate events"
    qa = users.filter(pl.col("email").str.ends_with("@reservia.test"))["id"]
    assert result.filter(pl.col("user_id").is_in(qa)).height == 0, "there are still events from test accounts"


def test_churn(data):
    events, users = data
    df = monthly_churn(clean(events, users), users)
    assert df.columns == ["month", "base", "churned", "rate"]
    got = {r["month"]: (r["base"], r["churned"]) for r in df.to_dicts()}
    for month, expected in EXPECTED.items():
        assert month in got, f"the month {month} is missing"
        assert got[month] == expected, f"{month}: your (base, churned) = {got[month]}"
