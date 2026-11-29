"""Scraping en vivo para la aplicación web.

Reutiliza la lógica del Método 1 de ``Actividad1.py`` (EA1/EA2): BeautifulSoup4 para
el HTML de BuscaLibre y la API pública de catálogo VTEX para Panamericana y
Librería Nacional. Las funciones de *parsing* son puras (reciben texto o JSON y
devuelven listas de diccionarios) para poder probarlas sin acceso a internet.

Selenium y Scrapy no se usan en el servidor: necesitan un navegador o un proceso
aparte y son demasiado pesados para un plan gratuito de hosting. Siguen
disponibles en ``Actividad1.py`` y se ejecutan en el pipeline de CI.
"""

from __future__ import annotations

import re
from urllib.parse import quote, quote_plus

import requests
from bs4 import BeautifulSoup

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

URL_BUSCALIBRE = "https://www.buscalibre.com.co/libros/buscar?q={q}"
TIENDAS_VTEX = {
    "Panamericana": "https://www.panamericana.com.co/api/catalog_system/pub/products/search?ft={q}",
    "Librería Nacional": "https://librerianacional.com/api/catalog_system/pub/products/search?ft={q}",
}


class ScrapingError(RuntimeError):
    """Se lanza cuando ninguna tienda pudo consultarse."""


def limpiar_precio(texto: object) -> int | None:
    """Convierte '$92,000 COP', '$ 92.000' o 92000.0 en el entero 92000.

    Devuelve ``None`` cuando el valor no contiene un precio (por ejemplo 'N/A').
    """
    if texto is None:
        return None
    if isinstance(texto, int | float):
        return int(texto) if texto > 0 else None
    texto = str(texto)
    # Se descartan decimales escritos como ",00" o ".00" al final.
    texto = re.sub(r"[.,]\d{2}(?!\d)\s*(COP)?\s*$", "", texto.strip())
    digitos = re.sub(r"\D", "", texto)
    if not digitos:
        return None
    valor = int(digitos)
    return valor if valor > 0 else None


def separar_miles(valor: int) -> str:
    """Formato colombiano con punto como separador de miles: 92000 -> '92.000'."""
    return f"{valor:,.0f}".replace(",", ".")


def formatear_precio(valor: int | None) -> str:
    """Precio en pesos colombianos: 92000 -> '$92.000 COP'."""
    return f"${separar_miles(valor)} COP" if valor else "Agotado / N/A"


def parse_vtex(productos: list, tienda: str, criterio: str, maximo: int = 5) -> list[dict]:
    """Extrae título, precio y enlace de la respuesta JSON de la API de catálogo VTEX."""
    resultados = []
    for prod in (productos or [])[:maximo]:
        items = prod.get("items") or [{}]
        sellers = items[0].get("sellers") or [{}]
        precio = sellers[0].get("commertialOffer", {}).get("Price", 0) or 0
        resultados.append(
            {
                "Método": "BeautifulSoup4 / API",
                "Tienda": tienda,
                "Criterio": criterio,
                "Título / Edición": prod.get("productTitle") or prod.get("productName") or "N/A",
                "Precio_COP": formatear_precio(limpiar_precio(precio)),
                "Enlace": prod.get("link", "N/A"),
            }
        )
    return resultados


def parse_buscalibre(html: str, criterio: str, maximo: int = 5) -> list[dict]:
    """Extrae los productos del HTML de búsqueda de BuscaLibre con BeautifulSoup4."""
    soup = BeautifulSoup(html, "html.parser")
    resultados = []
    for item in soup.select(".producto, .v2-search-item, div.item")[:maximo]:
        titulo = item.select_one(".tituloProducto, .nombre, .metatag-pro_title, h3, h2")
        precio = item.select_one(".precioAhora, .precio-ahora, .precio, span.precio")
        enlace = item.select_one("a")
        if not titulo:
            continue
        href = enlace.get("href") if enlace else None
        if href and href.startswith("/"):
            href = "https://www.buscalibre.com.co" + href
        resultados.append(
            {
                "Método": "BeautifulSoup4",
                "Tienda": "BuscaLibre",
                "Criterio": criterio,
                "Título / Edición": titulo.get_text(strip=True),
                "Precio_COP": precio.get_text(strip=True) if precio else "N/A",
                "Enlace": href or URL_BUSCALIBRE.format(q=quote_plus(criterio)),
            }
        )
    return resultados


def buscar_en_vivo(criterio: str, timeout: float = 10, maximo: int = 5, session=None) -> list[dict]:
    """Consulta las tres tiendas en tiempo real.

    Los errores de una tienda no detienen a las demás. Si ninguna responde se
    lanza ``ScrapingError`` para que la API devuelva un 503 controlado.
    """
    http = session or requests.Session()
    headers = {"User-Agent": USER_AGENT}
    q = quote_plus(criterio)  # BuscaLibre acepta espacios como '+'
    q_vtex = quote(criterio)  # La API VTEX solo acepta espacios como '%20'
    resultados: list[dict] = []
    errores = 0

    try:
        resp = http.get(URL_BUSCALIBRE.format(q=q), headers=headers, timeout=timeout)
        if resp.status_code == 200:
            resultados.extend(parse_buscalibre(resp.text, criterio, maximo))
        else:
            errores += 1
    except requests.RequestException:
        errores += 1

    for tienda, url in TIENDAS_VTEX.items():
        try:
            resp = http.get(url.format(q=q_vtex), headers=headers, timeout=timeout)
            if resp.status_code in (200, 206):
                resultados.extend(parse_vtex(resp.json(), tienda, criterio, maximo))
            else:
                errores += 1
        except (requests.RequestException, ValueError):
            errores += 1

    if errores == 1 + len(TIENDAS_VTEX):
        raise ScrapingError("Ninguna tienda respondió a la búsqueda")
    return resultados
