import pytest
import polars as pl

from tests.conftest import antes_de_diciembre
from retos.reto3_limpiar import churn_mensual, limpiar

# (base, bajas) esperados por mes con la definición del README
ESPERADO = {"2026-09": (1749, 65), "2026-10": (1762, 71), "2026-11": (1762, 80)}


@pytest.fixture(scope="module")
def datos(eventos, usuarios):
    return antes_de_diciembre(eventos), usuarios


def test_limpiar_quita_duplicados_y_pruebas(datos):
    eventos, usuarios = datos
    limpio = limpiar(eventos, usuarios)
    assert limpio.height < eventos.height
    ids = limpio["payload"].str.json_path_match("$.event_id")
    assert ids.n_unique() == limpio.height, "quedan eventos duplicados"
    qa = usuarios.filter(pl.col("email").str.ends_with("@reservia.test"))["id"]
    assert limpio.filter(pl.col("usuario_id").is_in(qa)).height == 0, "quedan eventos de cuentas de prueba"


def test_churn(datos):
    eventos, usuarios = datos
    df = churn_mensual(limpiar(eventos, usuarios), usuarios)
    assert df.columns == ["mes", "base", "bajas", "tasa"]
    obtenido = {f["mes"]: (f["base"], f["bajas"]) for f in df.to_dicts()}
    for mes, (base, bajas) in ESPERADO.items():
        assert mes in obtenido, f"falta el mes {mes}"
        assert obtenido[mes] == (base, bajas), f"{mes}: tienes (base, bajas) = {obtenido[mes]}"
