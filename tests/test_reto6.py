import pytest

from retos.reto4_pipeline import main

ESPERADO_DICIEMBRE = (1754, 61)  # (base, bajas)


def test_pipeline_con_la_version_nueva(version_nueva_publicada):
    if not version_nueva_publicada:
        pytest.skip("Aún no ha salido la versión nueva (make release).")
    tabla = main()  # sin `hasta`: todo el histórico
    assert tabla["mes"].to_list() == ["2026-09", "2026-10", "2026-11", "2026-12"]
    dic = tabla.filter(tabla["mes"] == "2026-12").row(0, named=True)
    assert (dic["base"], dic["bajas"]) == ESPERADO_DICIEMBRE, f"diciembre: {dic}"
