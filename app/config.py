"""Configuración de la aplicación a partir de variables de entorno.

Todas las opciones tienen un valor por defecto pensado para desarrollo local.
En Render se definen en ``render.yaml`` o en el panel *Environment* del servicio.
"""

import os
from dataclasses import dataclass
from pathlib import Path

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent


def _a_booleano(valor: str | None, por_defecto: bool) -> bool:
    """Convierte textos como 'true', '1', 'si' en booleanos."""
    if valor is None:
        return por_defecto
    return valor.strip().lower() in {"1", "true", "yes", "si", "sí", "on"}


@dataclass(frozen=True)
class Settings:
    app_env: str
    app_version: str
    dataset_path: Path
    enable_live_scraping: bool
    scraper_timeout: float
    git_commit: str


def obtener_settings() -> Settings:
    """Lee las variables de entorno en el momento de la llamada (facilita las pruebas)."""
    dataset = Path(os.getenv("DATASET_PATH", "Gomez_Nolberto_Analizando_EA1.csv"))
    if not dataset.is_absolute():
        dataset = RAIZ_PROYECTO / dataset

    return Settings(
        app_env=os.getenv("APP_ENV", "development"),
        app_version=os.getenv("APP_VERSION", "1.0.0"),
        dataset_path=dataset,
        enable_live_scraping=_a_booleano(os.getenv("ENABLE_LIVE_SCRAPING"), True),
        scraper_timeout=float(os.getenv("SCRAPER_TIMEOUT", "10")),
        # Render define RENDER_GIT_COMMIT automáticamente con el commit desplegado.
        git_commit=os.getenv("RENDER_GIT_COMMIT", "local"),
    )
