import pytest

from tests.conftest import antes_de_diciembre, limpieza_de_referencia
from retos.reto5_calidad import comprobar


def test_pasa_con_datos_sanos(eventos, usuarios):
    comprobar(limpieza_de_referencia(antes_de_diciembre(eventos), usuarios))


def test_para_con_la_version_nueva(eventos, usuarios, version_nueva_publicada):
    if not version_nueva_publicada:
        pytest.skip("Aún no ha salido la versión nueva (make release).")
    with pytest.raises(Exception) as error:
        comprobar(limpieza_de_referencia(eventos, usuarios))
    assert str(error.value).strip(), "el error debe explicar qué ha pasado"
