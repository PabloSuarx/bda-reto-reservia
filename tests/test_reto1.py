import json
from pathlib import Path

import polars as pl


def test_respuestas(usuarios, eventos):
    r = json.loads(Path("respuestas.json").read_text())
    assert r["n_usuarios"] == usuarios.height, "n_usuarios no coincide"
    assert sorted(r["planes"]) == sorted(usuarios["plan"].unique().to_list()), "planes no coincide"
    primero = str(eventos["ts"].min().date())
    assert r["primer_evento"] == primero, "primer_evento no coincide (formato AAAA-MM-DD)"
