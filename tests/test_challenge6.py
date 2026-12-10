import pytest

from challenges.challenge4_pipeline import main

EXPECTED_DECEMBER = (1754, 61)  # (base, churned)


def test_pipeline_with_the_new_version(new_version_released):
    if not new_version_released:
        pytest.skip("The new version is not released yet (make release).")
    table = main()  # no `until`: all the history
    assert table["month"].to_list() == ["2026-09", "2026-10", "2026-11", "2026-12"]
    dec = table.filter(table["month"] == "2026-12").row(0, named=True)
    assert (dec["base"], dec["churned"]) == EXPECTED_DECEMBER, f"December: {dec}"
