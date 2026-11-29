"""Pruebas de integración de la API FastAPI con TestClient."""

from app import scraper


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    cuerpo = resp.json()
    assert cuerpo["status"] == "ok"
    assert cuerpo["dataset_disponible"] is True


def test_health_refleja_variables_de_entorno(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("APP_VERSION", "9.9.9")
    monkeypatch.setenv("RENDER_GIT_COMMIT", "abc123")
    cuerpo = client.get("/health").json()
    assert cuerpo["env"] == "production"
    assert cuerpo["version"] == "9.9.9"
    assert cuerpo["commit"] == "abc123"


def test_pagina_principal(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    assert "La casa de los espíritus" in resp.text
    assert "Panamericana" in resp.text
    assert "$92.000 COP" in resp.text
    assert "$92,000" not in resp.text


def test_pagina_principal_filtrada(client):
    resp = client.get("/", params={"tienda": "BuscaLibre"})
    assert resp.status_code == 200
    assert "El Rithmatista" in resp.text


def test_listar_libros(client):
    cuerpo = client.get("/api/libros").json()
    assert cuerpo["total"] == len(cuerpo["resultados"]) > 0


def test_listar_libros_filtrados(client):
    cuerpo = client.get("/api/libros", params={"tienda": "Panamericana", "criterio": "9786287737433"}).json()
    assert cuerpo["total"] >= 1
    assert all(r["Tienda"] == "Panamericana" for r in cuerpo["resultados"])


def test_estadisticas(client):
    cuerpo = client.get("/api/estadisticas").json()
    assert cuerpo["isbn_objetivo"] == "9786287737433"
    assert cuerpo["mejor_oferta_isbn"]["Precio"] == 92000
    assert len(cuerpo["por_tienda"]) >= 3


def test_buscar_en_vivo_simulado(client, monkeypatch):
    def falso(q, timeout=10, maximo=5, session=None):
        return [{"Tienda": "Panamericana", "Título / Edición": q, "Precio_COP": "$1 COP", "Enlace": "#"}]

    monkeypatch.setattr(scraper, "buscar_en_vivo", falso)
    cuerpo = client.get("/api/buscar", params={"q": "Allende"}).json()
    assert cuerpo["total"] == 1
    assert cuerpo["resultados"][0]["Título / Edición"] == "Allende"


def test_buscar_sin_red_devuelve_503(client, monkeypatch):
    def falla(*args, **kwargs):
        raise scraper.ScrapingError("Ninguna tienda respondió")

    monkeypatch.setattr(scraper, "buscar_en_vivo", falla)
    assert client.get("/api/buscar", params={"q": "Allende"}).status_code == 503


def test_buscar_deshabilitado(client, monkeypatch):
    monkeypatch.setenv("ENABLE_LIVE_SCRAPING", "false")
    assert client.get("/api/buscar", params={"q": "Allende"}).status_code == 503


def test_buscar_valida_parametro(client):
    assert client.get("/api/buscar", params={"q": "a"}).status_code == 422


def test_documentacion_openapi(client):
    assert client.get("/openapi.json").status_code == 200
