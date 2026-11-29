"""Pruebas unitarias de las funciones de scraping (sin acceso a internet)."""

import pytest
import requests

from app import scraper


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("$92,000 COP", 92000),
        ("$92.000 COP", 92000),
        ("$1.250.000", 1250000),
        ("$ 95.900", 95900),
        ("$92.000,00", 92000),
        (92000.0, 92000),
        (0, None),
        ("N/A", None),
        ("Agotado / N/A", None),
        (None, None),
    ],
)
def test_limpiar_precio(entrada, esperado):
    assert scraper.limpiar_precio(entrada) == esperado


def test_formatear_precio():
    assert scraper.formatear_precio(92000) == "$92.000 COP"
    assert scraper.formatear_precio(1250000) == "$1.250.000 COP"
    assert scraper.formatear_precio(None) == "Agotado / N/A"


def test_parse_vtex(vtex_json):
    filas = scraper.parse_vtex(vtex_json, "Panamericana", "9786287737433")
    assert len(filas) == 3
    assert filas[0]["Título / Edición"] == "La casa de los espíritus"
    assert filas[0]["Precio_COP"] == "$92.000 COP"
    assert filas[1]["Precio_COP"] == "Agotado / N/A"
    assert filas[2]["Título / Edición"] == "Producto sin vendedores"
    assert all(f["Tienda"] == "Panamericana" for f in filas)


def test_parse_vtex_respeta_maximo(vtex_json):
    assert len(scraper.parse_vtex(vtex_json, "Panamericana", "x", maximo=1)) == 1


def test_parse_vtex_vacio():
    assert scraper.parse_vtex([], "Panamericana", "x") == []


def test_parse_buscalibre(buscalibre_html):
    filas = scraper.parse_buscalibre(buscalibre_html, "Isabel Allende")
    assert len(filas) == 2  # el elemento sin título se descarta
    assert filas[0]["Título / Edición"] == "La Casa de los Espíritus"
    assert filas[0]["Precio_COP"] == "$ 95.900"
    assert filas[0]["Enlace"].startswith("https://www.buscalibre.com.co/libro-la-casa")
    assert filas[1]["Precio_COP"] == "N/A"


class _Respuesta:
    def __init__(self, status_code=200, text="", payload=None):
        self.status_code = status_code
        self.text = text
        self._payload = payload

    def json(self):
        return self._payload


class _SesionFalsa:
    """Simula requests.Session devolviendo respuestas según la URL."""

    def __init__(self, html, vtex, falla_todo=False):
        self.html, self.vtex, self.falla_todo = html, vtex, falla_todo
        self.urls = []

    def get(self, url, headers=None, timeout=None):
        self.urls.append(url)
        if self.falla_todo:
            raise requests.ConnectionError("sin red")
        if "buscalibre" in url:
            return _Respuesta(text=self.html)
        return _Respuesta(payload=self.vtex)


def test_buscar_en_vivo_combina_tiendas(buscalibre_html, vtex_json):
    sesion = _SesionFalsa(buscalibre_html, vtex_json)
    filas = scraper.buscar_en_vivo("casa espiritus", session=sesion, maximo=2)
    tiendas = {f["Tienda"] for f in filas}
    assert tiendas == {"BuscaLibre", "Panamericana", "Librería Nacional"}
    assert len(sesion.urls) == 3
    assert "casa+espiritus" in sesion.urls[0]  # BuscaLibre
    assert all("casa%20espiritus" in u for u in sesion.urls[1:])  # API VTEX


def test_buscar_en_vivo_sin_red_lanza_error():
    sesion = _SesionFalsa("", [], falla_todo=True)
    with pytest.raises(scraper.ScrapingError):
        scraper.buscar_en_vivo("x", session=sesion)
