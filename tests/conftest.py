"""Configuración compartida de pytest."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def vtex_json():
    return json.loads((FIXTURES / "vtex_respuesta.json").read_text(encoding="utf-8"))


@pytest.fixture
def buscalibre_html():
    return (FIXTURES / "buscalibre.html").read_text(encoding="utf-8")


@pytest.fixture
def client(monkeypatch):
    """Cliente HTTP de pruebas con la configuración por defecto."""
    monkeypatch.delenv("DATASET_PATH", raising=False)
    monkeypatch.setenv("ENABLE_LIVE_SCRAPING", "true")
    from app.main import app

    return TestClient(app)
