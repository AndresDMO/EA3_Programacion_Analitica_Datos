# Comparador de precios de libros · EA3 Optimización de procesos de desarrollo

[![CI/CD](https://github.com/AndresDMO/EA3_Programacion_Analitica_Datos/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/AndresDMO/EA3_Programacion_Analitica_Datos/actions/workflows/ci-cd.yml)
![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.165-009688)
![Render](https://img.shields.io/badge/deploy-Render-46E3B7)

| | |
|---|---|
| **Estudiantes** | Nolberto Carmen Gómez · Andrés David Mesa |
| **Grupo** | 19 |
| **Institución** | IU Digital de Antioquia |
| **Asignatura** | Programación para Análisis de Datos |
| **Docente** | Andrés Felipe Palacio Angel |
| **Evidencia** | EA3 – Optimización de procesos de desarrollo |
| **Aplicación publicada** | <https://comparador-precios-libros.onrender.com> |
| **Repositorio EA1/EA2** | [nolbertoCarmenGomez1995/AnalisisDatosNolberto_Andres](https://github.com/nolbertoCarmenGomez1995/AnalisisDatosNolberto_Andres) |

## Tabla de contenido

1. [Introducción](#1-introducción)
2. [Arquitectura y flujo DevOps](#2-arquitectura-y-flujo-devops)
3. [Estructura del proyecto](#3-estructura-del-proyecto)
4. [Instalación](#4-instalación)
5. [Uso](#5-uso)
6. [Pruebas automatizadas](#6-pruebas-automatizadas)
7. [Automatización con GitHub Actions](#7-automatización-con-github-actions)
8. [Despliegue en Render](#8-despliegue-en-render)
9. [Flujo de trabajo con Git](#9-flujo-de-trabajo-con-git)
10. [Resultados](#10-resultados)
11. [Referencias](#11-referencias)

---

## 1. Introducción

En las evidencias 1 y 2 construimos un scraper en Python (`Actividad1.py`) que compara el precio del libro
**_La casa de los espíritus_ de Isabel Allende (ISBN 9786287737433)** en tres librerías colombianas
(BuscaLibre, Panamericana y Librería Nacional) usando **BeautifulSoup4, Selenium y Scrapy**. También
montamos un primer pipeline de integración continua que ejecutaba el scraper y generaba el dataset
`Gomez_Nolberto_Analizando_EA1.csv`.

En esta tercera evidencia convertimos ese trabajo en un **servicio web real**:

- Una **aplicación web con FastAPI** que muestra el dataset, calcula estadísticas por tienda y permite
  hacer **búsquedas en vivo** en las tres librerías por ISBN, autor o título.

> **¿Qué es el ISBN?** Es el *International Standard Book Number*, un código único de 13 dígitos que
> identifica una edición específica de un libro (aparece junto al código de barras). Buscar por ISBN
> garantiza comparar exactamente la misma edición en todas las tiendas; buscar por título devuelve
> todas las ediciones disponibles, cada una con su propio precio.
- Un **pipeline CI/CD con GitHub Actions** que revisa el código (lint), ejecuta **37 pruebas
  automatizadas** en tres versiones de Python, corre el scraper original y, si todo pasa en `main`,
  **despliega automáticamente** la aplicación en **Render** y verifica que quedó en línea.

## 2. Arquitectura y flujo DevOps

```mermaid
flowchart LR
    dev["Desarrollador<br/>rama feature/*"] -->|push / PR| gh["GitHub<br/>repositorio"]
    gh --> lint["Job lint<br/>ruff"]
    gh --> test["Job test<br/>pytest 3.12 · 3.13 · 3.14"]
    gh --> scr["Job scraping<br/>Actividad1.py"]
    lint --> dep{"¿rama main<br/>y todo verde?"}
    test --> dep
    dep -->|sí| hook["Job deploy<br/>POST Deploy Hook"]
    hook --> render["Render<br/>build + start uvicorn"]
    render --> smoke["Job smoke-test<br/>GET /health"]
    smoke --> user["Usuarios<br/>https://...onrender.com"]
    scr -.->|artefacto CSV| gh
```

| Capa | Tecnología | Función |
|---|---|---|
| Extracción | BeautifulSoup4, API VTEX, Selenium, Scrapy | Obtener títulos, precios y enlaces |
| Datos | pandas | Limpiar precios, filtrar y calcular estadísticas |
| Aplicación | FastAPI + Jinja2 + Uvicorn | Página web y API REST con documentación Swagger |
| Calidad | ruff, pytest, pytest-cov | Lint, pruebas unitarias y de integración, cobertura |
| CI/CD | GitHub Actions | Automatizar lint → pruebas → despliegue → verificación |
| Nube | Render (plan gratuito) | Alojar el servicio web con HTTPS |

## 3. Estructura del proyecto

```
.
├── .github/workflows/ci-cd.yml   # Pipeline CI/CD comentado paso a paso
├── app/
│   ├── config.py                 # Configuración por variables de entorno
│   ├── datos.py                  # Carga del CSV, filtros y estadísticas (pandas)
│   ├── main.py                   # Aplicación FastAPI (rutas web y API)
│   ├── scraper.py                # Scraping en vivo (BS4 + API VTEX) reutilizado de EA1
│   ├── static/styles.css
│   └── templates/index.html
├── tests/                        # 37 pruebas (pytest) + fixtures HTML/JSON sin red
├── docs/
│   ├── Carmen_Nolberto_Mesa_Andres_Actividad_EA3.docx   # Informe (normas APA 7)
│   ├── Carmen_Nolberto_Mesa_Andres_Actividad_EA3.pdf    # Informe en PDF
│   └── capturas/                     # Capturas de la app, pruebas, Actions y Render
├── Carmen_Nolberto_Mesa_Andres_Actividad_EA3.ipynb  # Notebook de entrega (anexo de código ejecutado)
├── Actividad1.py                 # Scraper original EA1/EA2 (BS4 + Selenium + Scrapy)
├── Gomez_Nolberto_Analizando_EA1.csv  # Dataset generado en EA1/EA2
├── render.yaml                   # Blueprint de Render (infraestructura como código)
├── requirements.txt              # Dependencias de ejecución
├── requirements-dev.txt          # + herramientas de pruebas y lint
├── requirements-scraping.txt     # + Selenium, Scrapy y cloudscraper (Actividad1.py)
├── pyproject.toml                # Configuración de pytest, ruff y coverage
└── .python-version               # Python 3.14
```

## 4. Instalación

Requisitos: **Python 3.12 o superior** (recomendado 3.14) y **Git**.

```bash
git clone https://github.com/AndresDMO/EA3_Programacion_Analitica_Datos.git
```

```bash
cd EA3_Programacion_Analitica_Datos
```

Crear y activar un entorno virtual (Linux/macOS):

```bash
python -m venv .venv && source .venv/bin/activate
```

En Windows (PowerShell):

```bash
python -m venv .venv; .venv\Scripts\Activate.ps1
```

Instalar dependencias de la aplicación y de pruebas:

```bash
pip install -r requirements-dev.txt
```

Opcional, solo para ejecutar el scraper completo de EA1/EA2 (necesita Google Chrome instalado):

```bash
pip install -r requirements-scraping.txt
```

## 5. Uso

### 5.1 Levantar la aplicación en local

```bash
uvicorn app.main:app --reload
```

| URL | Descripción |
|---|---|
| http://127.0.0.1:8000/ | Página web: artículo analizado, resumen por tienda, dataset con filtros y búsqueda en vivo |
| http://127.0.0.1:8000/docs | Documentación interactiva de la API (Swagger UI) |
| http://127.0.0.1:8000/health | Estado del servicio (lo usan Render y el pipeline) |

![Página principal](docs/capturas/01_pagina_principal.png)

### 5.2 Endpoints de la API

| Método | Ruta | Parámetros | Respuesta |
|---|---|---|---|
| GET | `/health` | – | `status`, `version`, `env`, `commit`, `dataset_disponible`, `scraping_en_vivo` |
| GET | `/api/libros` | `tienda`, `criterio` (opcionales) | Registros del dataset filtrados |
| GET | `/api/estadisticas` | – | Mínimo, máximo y promedio por tienda + mejor oferta del ISBN |
| GET | `/api/buscar` | `q` (2–100 caracteres) | Resultados en tiempo real de las tres tiendas (503 si no hay conexión) |

Ejemplos:

```bash
curl "http://127.0.0.1:8000/api/libros?tienda=Panamericana&criterio=9786287737433"
```

```bash
curl "http://127.0.0.1:8000/api/buscar?q=La%20casa%20de%20los%20espiritus"
```

![Búsqueda en vivo](docs/capturas/03_busqueda_en_vivo.png)

### 5.3 Variables de entorno

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `APP_ENV` | `development` | Nombre del entorno (`production` en Render) |
| `APP_VERSION` | `1.0.0` | Versión mostrada en `/health` y en el pie de página |
| `DATASET_PATH` | `Gomez_Nolberto_Analizando_EA1.csv` | Ruta del CSV (relativa a la raíz del proyecto) |
| `ENABLE_LIVE_SCRAPING` | `true` | Activa o desactiva `/api/buscar` |
| `SCRAPER_TIMEOUT` | `10` | Segundos máximos de espera por tienda |
| `RENDER_GIT_COMMIT` | `local` | La define Render automáticamente con el commit desplegado |

### 5.4 Ejecutar el scraper original (EA1/EA2)

```bash
python Actividad1.py
```

Genera `Gomez_Nolberto_Analizando_EA1.csv` con los resultados de BeautifulSoup4, Selenium y Scrapy y
muestra las métricas de tiempo de cada herramienta.

## 6. Pruebas automatizadas

```bash
pytest --cov=app --cov-report=term-missing
```

```bash
ruff check .
```

| Archivo | Tipo | Qué valida |
|---|---|---|
| `tests/test_scraper.py` | Unitarias | Limpieza de precios (`$92,000 COP`, `$ 95.900`, `N/A`…), parsing del JSON VTEX y del HTML de BuscaLibre con *fixtures* locales, combinación de tiendas y manejo de errores de red |
| `tests/test_datos.py` | Unitarias | Columnas del CSV, enlaces absolutos, filtros, estadísticas y mejor oferta |
| `tests/test_api.py` | Integración | Todas las rutas con `TestClient`, variables de entorno, scraping simulado, error 503 y validación de parámetros |

Las pruebas **no dependen de internet**: las respuestas de las tiendas se simulan, así el pipeline es
estable aunque los sitios cambien. Resultado actual: **37 pruebas exitosas, cobertura 99 %**.

![Resultado de pytest](docs/capturas/06_pruebas_pytest.png)

## 7. Automatización con GitHub Actions

El archivo [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) contiene el pipeline completo y
cada paso está comentado en el propio archivo.

### 7.1 Disparadores

| Evento | Cuándo | Qué se ejecuta |
|---|---|---|
| `push` | En cualquier rama | lint, test, scraping (+ deploy y smoke-test si la rama es `main`) |
| `pull_request` | PR hacia `main` o `develop` | lint, test, scraping (nunca despliega) |
| `workflow_dispatch` | Botón **Run workflow** en la pestaña Actions | Igual que un push en la rama elegida |

`concurrency` cancela ejecuciones antiguas de la misma rama y `permissions: contents: read` limita el
token del pipeline a solo lectura.

### 7.2 Jobs y pasos

| # | Job | Depende de | Pasos | Si falla… |
|---|---|---|---|---|
| 1 | **lint** | – | checkout → Python 3.14 con caché pip → instala ruff → `ruff check .` | Bloquea el despliegue |
| 2 | **test** (matriz 3.12, 3.13, 3.14) | – | checkout → Python → `pip install -r requirements-dev.txt` → `pytest --cov --cov-fail-under=80 --junitxml` → resumen en la ejecución → sube `coverage.xml` y `reporte-pruebas.xml` como artefactos | Bloquea el despliegue |
| 3 | **scraping** | – | checkout → Python → `pip install -r requirements-scraping.txt` → `py_compile` → `python Actividad1.py` → verifica filas del CSV → sube el CSV como artefacto | Solo avisa (`continue-on-error`), porque depende de sitios externos |
| 4 | **deploy** | lint, test | Solo en `main`. Hace `POST` al Deploy Hook de Render guardado en el secret `RENDER_DEPLOY_HOOK_URL`. Si el secret no existe muestra una advertencia y no falla | – |
| 5 | **smoke-test** | deploy | Consulta `RENDER_APP_URL/health` cada 30 s (hasta 15 min) hasta que el campo `commit` coincide con el commit del push; luego prueba `/` y `/api/estadisticas` | Marca la ejecución en rojo |

### 7.3 Cómo ver y ejecutar el pipeline

1. Ir a la pestaña **Actions** del repositorio.
2. Seleccionar **CI/CD - Comparador de precios (FastAPI + Render)**.
3. Abrir una ejecución para ver cada job, sus registros y el **Summary** con la tabla de pruebas y los
   artefactos descargables.
4. Para lanzarlo a mano: **Run workflow** → elegir rama → **Run workflow**.

![Ejecución del pipeline en GitHub Actions](docs/capturas/07_actions_pipeline.png)

![Resumen de la ejecución: pruebas, smoke test y artefactos](docs/capturas/08_actions_resumen.png)

## 8. Despliegue en Render

### 8.1 Pasos para crear el servicio (una sola vez)

1. Crear una cuenta en <https://render.com> con **Sign in with GitHub** usando la cuenta dueña del
   repositorio.
2. En el panel: **New → Blueprint** y seleccionar el repositorio `EA3_Programacion_Analitica_Datos`.
   Render lee [`render.yaml`](render.yaml) y propone el servicio `comparador-precios-libros`.
   *(Alternativa manual: **New → Web Service**, runtime Python, con los mismos comandos de la tabla 8.2.)*
3. Confirmar con **Apply**. El primer build tarda unos minutos; al final aparece la URL pública
   `https://comparador-precios-libros.onrender.com` (o similar).
4. En el servicio: **Settings → Deploy Hook → Copy**. Es una URL secreta que ordena un despliegue.
5. En GitHub: **Settings → Secrets and variables → Actions**:
   - pestaña **Secrets** → **New repository secret** → nombre `RENDER_DEPLOY_HOOK_URL`, valor: la URL
     del paso 4.
   - pestaña **Variables** → **New repository variable** → nombre `RENDER_APP_URL`, valor: la URL
     pública del paso 3 (sin `/` al final).
6. Hacer un push o merge a `main` (o **Run workflow**). El job **deploy** dispara el despliegue y
   **smoke-test** confirma que la nueva versión responde.

### 8.2 Configuración del servicio

| Parámetro | Valor | Motivo |
|---|---|---|
| Runtime | Python 3.14.10 (`PYTHON_VERSION`) | Igual a la versión probada en CI |
| Build command | `pip install -r requirements.txt` | Solo dependencias de ejecución (sin Selenium/Scrapy) |
| Start command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` | Render asigna el puerto en `$PORT` |
| Health check | `/health` | Render solo publica la versión si responde 200 |
| Auto-Deploy | Desactivado | El despliegue lo controla GitHub Actions después de las pruebas |
| Plan | Free | Se suspende tras 15 min sin tráfico; la primera visita tarda ~1 min |

Variables de entorno definidas en `render.yaml`: `APP_ENV=production`, `APP_VERSION=1.0.0`,
`DATASET_PATH`, `ENABLE_LIVE_SCRAPING=true`, `SCRAPER_TIMEOUT=10`. Se pueden cambiar en
**Environment** del servicio sin tocar el código.

### 8.3 Secrets y variables de GitHub

| Nombre | Tipo | Usado por | Contenido |
|---|---|---|---|
| `RENDER_DEPLOY_HOOK_URL` | Secret | job `deploy` | URL privada del Deploy Hook (nunca se escribe en el código) |
| `RENDER_APP_URL` | Variable | job `smoke-test` | URL pública del servicio |

Aplicación en producción: <https://comparador-precios-libros.onrender.com> · estado: <https://comparador-precios-libros.onrender.com/health>

![Servicio en Render](docs/capturas/09_render_servicio.png)

![Aplicación en producción](docs/capturas/10_app_en_produccion.png)

## 9. Flujo de trabajo con Git

```
main      ●───────────────●──────────────●   ← producción (despliegue automático)
           \             /              /
develop     ●───●───────●──────●───────●     ← integración (CI en cada push)
                 \     /        \     /
feature/*         ●───●          ●───●       ← una rama por tarea
```

1. Crear rama: `git checkout -b feature/nombre-tarea develop`.
2. Commits pequeños con prefijo convencional (`feat:`, `fix:`, `test:`, `ci:`, `docs:`).
3. `git push -u origin feature/nombre-tarea` → el pipeline ejecuta lint y pruebas.
4. Abrir **Pull Request** hacia `develop`; el compañero revisa y se fusiona solo si el pipeline está verde.
5. Para publicar: PR de `develop` a `main`. Al fusionar se ejecuta el despliegue en Render.

## 10. Resultados

- Aplicación FastAPI con 5 rutas, interfaz web y documentación Swagger automática.
- 37 pruebas automatizadas con 99 % de cobertura del paquete `app/`, ejecutadas en Python 3.12, 3.13 y 3.14.
- Pipeline de 5 jobs: lint → pruebas → scraping → despliegue → verificación en producción.
- Despliegue continuo en Render controlado por GitHub Actions mediante Deploy Hook y variables de entorno.
- Dataset EA1/EA2: el ISBN 9786287737433 se encontró a **$92.000 COP** en Panamericana y Librería Nacional.
  En la búsqueda en vivo del 29/11/2026 el mismo título apareció a **$64.400 COP** en ambas tiendas,
  lo que muestra el valor de automatizar la consulta.

Entregables (nomenclatura `Apellido_Nombre_Actividad_EA3`):

- Informe: [`docs/Carmen_Nolberto_Mesa_Andres_Actividad_EA3.docx`](docs/Carmen_Nolberto_Mesa_Andres_Actividad_EA3.docx) · [PDF](docs/Carmen_Nolberto_Mesa_Andres_Actividad_EA3.pdf)
- Jupyter: [`Carmen_Nolberto_Mesa_Andres_Actividad_EA3.ipynb`](Carmen_Nolberto_Mesa_Andres_Actividad_EA3.ipynb) — recorre el dataset, la lógica de la app, las pruebas, el pipeline y la verificación del servicio en Render, con sus resultados ya ejecutados.

## 11. Referencias

Allende, I. (1982). *La casa de los espíritus*. Plaza & Janés.

Chacon, S., y Straub, B. (2014). *Pro Git* (2.ª ed.). Apress. https://git-scm.com/book/es/v2

GitHub. (s.f.). *Documentación de GitHub Actions*. Recuperado el 29 de noviembre de 2026, de https://docs.github.com/es/actions

Humble, J., y Farley, D. (2010). *Continuous delivery: Reliable software releases through build, test, and deployment automation*. Addison-Wesley.

Kim, G., Humble, J., Debois, P., y Willis, J. (2016). *The DevOps handbook: How to create world-class agility, reliability, and security in technology organizations*. IT Revolution Press.

McKinney, W. (2022). *Python for data analysis: Data wrangling with pandas, NumPy, and Jupyter* (3.ª ed.). O'Reilly Media.

Mitchell, R. (2018). *Web scraping with Python: Collecting more data from the modern web* (2.ª ed.). O'Reilly Media.

Ramírez, S. (s.f.). *FastAPI*. Recuperado el 29 de noviembre de 2026, de https://fastapi.tiangolo.com/es/

Render. (s.f.-a). *Deploy hooks*. Recuperado el 29 de noviembre de 2026, de https://render.com/docs/deploy-hooks

Render. (s.f.-b). *Blueprint YAML reference*. Recuperado el 29 de noviembre de 2026, de https://render.com/docs/blueprint-spec
