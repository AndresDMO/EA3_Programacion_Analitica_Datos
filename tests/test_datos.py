"""Pruebas de carga, filtrado y estadísticas del dataset de EA1/EA2."""

import pytest

from app import datos
from app.config import obtener_settings


@pytest.fixture(scope="module")
def df():
    return datos.cargar_dataset(obtener_settings().dataset_path)


def test_dataset_tiene_columnas_y_filas(df):
    assert set(datos.COLUMNAS).issubset(df.columns)
    assert len(df) > 0
    assert "Precio" in df.columns


def test_enlaces_relativos_se_vuelven_absolutos(df):
    assert df["Enlace"].str.startswith(("http", "N/A")).all()


def test_filtrar_por_tienda_sin_mayusculas(df):
    filtrado = datos.filtrar(df, tienda="panamericana")
    assert len(filtrado) > 0
    assert set(filtrado["Tienda"]) == {"Panamericana"}


def test_filtrar_por_criterio(df):
    filtrado = datos.filtrar(df, criterio="9786287737433")
    assert len(filtrado) > 0
    assert set(filtrado["Criterio"]) == {"9786287737433"}


def test_estadisticas_por_tienda(df):
    resumen = {e["tienda"]: e for e in datos.estadisticas_por_tienda(df)}
    assert {"Panamericana", "Librería Nacional", "BuscaLibre"} <= set(resumen)
    pana = resumen["Panamericana"]
    assert pana["precio_min"] <= pana["precio_promedio"] <= pana["precio_max"]
    assert resumen["BuscaLibre"]["precio_min"] is None  # BuscaLibre no publicó precio


def test_mejor_oferta_isbn(df):
    mejor = datos.mejor_oferta(df, "9786287737433")
    assert mejor is not None
    assert mejor["Precio"] == 92000
    assert mejor["Precio_COP"] == "$92.000 COP"  # punto como separador de miles


def test_mejor_oferta_inexistente(df):
    assert datos.mejor_oferta(df, "no-existe") is None


def test_dataset_invalido(tmp_path):
    ruta = tmp_path / "malo.csv"
    ruta.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        datos.cargar_dataset(ruta)
