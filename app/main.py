"""Aplicación FastAPI: comparador de precios de libros en librerías de Colombia.

Ejecutar en local:
    uvicorn app.main:app --reload

Documentación interactiva de la API: http://127.0.0.1:8000/docs
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import datos, scraper
from app.config import obtener_settings

BASE = Path(__file__).resolve().parent
ISBN_OBJETIVO = "9786287737433"

app = FastAPI(
    title="Comparador de precios de libros - EA3",
    description=(
        "API y sitio web construidos sobre el scraper de EA1/EA2 (BeautifulSoup4, "
        "Selenium y Scrapy). Muestra el dataset de precios y permite búsquedas en vivo."
    ),
    version=obtener_settings().app_version,
)
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")
templates.env.filters["miles"] = scraper.separar_miles


@lru_cache(maxsize=4)
def _dataset_en_cache(ruta: str):
    return datos.cargar_dataset(Path(ruta))


def obtener_dataset():
    """Carga el CSV una sola vez por ruta (cambia si DATASET_PATH cambia)."""
    return _dataset_en_cache(str(obtener_settings().dataset_path))


@app.get("/health", tags=["Monitoreo"])
def health():
    """Verificación de salud usada por Render y por el smoke test del pipeline."""
    cfg = obtener_settings()
    return {
        "status": "ok",
        "version": cfg.app_version,
        "env": cfg.app_env,
        "commit": cfg.git_commit,
        "dataset_disponible": cfg.dataset_path.exists(),
        "scraping_en_vivo": cfg.enable_live_scraping,
    }


@app.get("/api/libros", tags=["Dataset"])
def listar_libros(
    tienda: str | None = Query(None, description="Filtra por tienda, p. ej. Panamericana"),
    criterio: str | None = Query(None, description="ISBN, autor o título buscado"),
):
    """Registros del dataset generado por el scraper de EA1/EA2."""
    df = datos.filtrar(obtener_dataset(), tienda=tienda, criterio=criterio)
    return {"total": len(df), "resultados": datos.a_registros(df)}


@app.get("/api/estadisticas", tags=["Dataset"])
def estadisticas():
    """Precio mínimo, máximo y promedio por tienda, y la mejor oferta del ISBN analizado."""
    df = obtener_dataset()
    return {
        "por_tienda": datos.estadisticas_por_tienda(df),
        "isbn_objetivo": ISBN_OBJETIVO,
        "mejor_oferta_isbn": datos.mejor_oferta(df, ISBN_OBJETIVO),
    }


@app.get("/api/buscar", tags=["Scraping en vivo"])
def buscar(q: str = Query(..., min_length=2, max_length=100, description="ISBN, autor o título")):
    """Consulta BuscaLibre, Panamericana y Librería Nacional en tiempo real."""
    cfg = obtener_settings()
    if not cfg.enable_live_scraping:
        raise HTTPException(status_code=503, detail="El scraping en vivo está deshabilitado")
    try:
        resultados = scraper.buscar_en_vivo(q, timeout=cfg.scraper_timeout)
    except scraper.ScrapingError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"criterio": q, "total": len(resultados), "resultados": resultados}


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def inicio(request: Request, tienda: str | None = None, criterio: str | None = None):
    """Página principal con el resumen de precios y la tabla del dataset."""
    df = obtener_dataset()
    filtrado = datos.filtrar(df, tienda=tienda, criterio=criterio)
    cfg = obtener_settings()
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "registros": datos.a_registros(filtrado),
            "estadisticas": datos.estadisticas_por_tienda(df),
            "mejor": datos.mejor_oferta(df, ISBN_OBJETIVO),
            "isbn": ISBN_OBJETIVO,
            "tiendas": sorted(df["Tienda"].unique()),
            "criterios": sorted(df["Criterio"].unique()),
            "tienda_sel": tienda or "",
            "criterio_sel": criterio or "",
            "cfg": cfg,
        },
    )
