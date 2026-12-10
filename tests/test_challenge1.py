import json
from pathlib import Path


def test_answers(users, events):
    a = json.loads(Path("answers.json").read_text())
    assert a["n_users"] == users.height, "n_users is not correct"
    assert sorted(a["plans"]) == sorted(users["plan"].unique().to_list()), "plans is not correct"
    first = str(events["ts"].min().date())
    assert a["first_event"] == first, "first_event is not correct (format YYYY-MM-DD)"
