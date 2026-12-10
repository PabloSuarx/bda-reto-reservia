import pytest

from challenges.challenge5_quality import check
from tests.conftest import before_december, reference_clean


def test_passes_with_correct_data(events, users):
    check(reference_clean(before_december(events), users))


def test_stops_with_the_new_version(events, users, new_version_released):
    if not new_version_released:
        pytest.skip("The new version is not released yet (make release).")
    with pytest.raises(Exception) as error:
        check(reference_clean(events, users))
    assert str(error.value).strip(), "the error must say what happened"
