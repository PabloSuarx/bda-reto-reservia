import pathlib

from challenges.challenge4_pipeline import main
from lib.connection import buckets, read_parquet


def test_pipeline_history():
    table = main(until="2026-12-01")
    assert table["month"].to_list() == ["2026-09", "2026-10", "2026-11"]
    assert {"raw", "clean"} <= set(buckets())
    assert read_parquet("clean", "monthly_churn.parquet").height == 3
    assert read_parquet("clean", "events.parquet").height > 0
    report = pathlib.Path("report.md")
    assert report.exists() and "2026-10" in report.read_text()
