# Comparador de precios de libros - EA3 Optimización de procesos de desarrollo

[![CI/CD](https://github.com/AndresDMO/EA3_Programacion_Analitica_Datos/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/AndresDMO/EA3_Programacion_Analitica_Datos/actions/workflows/ci-cd.yml)

| | |
|---|---|
| **Estudiantes** | Nolberto Carmen Gómez y Andrés David Mesa |
| **Grupo** | 19 |
| **Institución** | IU Digital de Antioquia |
| **Asignatura** | Programación para Análisis de Datos |
| **Docente** | Andrés Felipe Palacio Angel |
| **Evidencia** | EA3 - Optimización de procesos de desarrollo |
| **Aplicación publicada** | <https://comparador-precios-libros.onrender.com> |
| **Repositorio de la EA1 y EA2** | [nolbertoCarmenGomez1995/AnalisisDatosNolberto_Andres](https://github.com/nolbertoCarmenGomez1995/AnalisisDatosNolberto_Andres) |

## Contenido

1. [Introducción](#1-introducción)
2. [Arquitectura y flujo DevOps](#2-arquitectura-y-flujo-devops)
3. [Estructura del proyecto](#3-estructura-del-proyecto)
4. [Instalación](#4-instalación)
5. [Uso](#5-uso)
6. [Pruebas automatizadas](#6-pruebas-automatizadas)
7. [Automatización con GitHub Actions](#7-automatización-con-github-actions)
8. [Despliegue en Render](#8-despliegue-en-render)
9. [Flujo de trabajo con Git](#9-flujo-de-trabajo-con-git)
10. [Resultados y entregables](#10-resultados-y-entregables)
11. [Referencias](#11-referencias)

## 1. Introducción

En las evidencias 1 y 2 hicimos un scraper en Python (`Actividad1.py`) que compara el precio del libro
*La casa de los espíritus* de Isabel Allende (ISBN 9786287737433) en tres librerías de Colombia:
BuscaLibre, Panamericana y Librería Nacional. Para eso usamos BeautifulSoup4, Selenium y Scrapy. Ese
script genera el archivo `Gomez_Nolberto_Analizando_EA1.csv` con los resultados.

En esta tercera evidencia convertimos ese trabajo en una aplicación web:

- Hicimos una **aplicación con FastAPI** que muestra el dataset, calcula estadísticas por tienda y
  permite buscar precios en tiempo real por ISBN, autor o título.
- Configuramos un **pipeline CI/CD con GitHub Actions** que revisa el código, corre 37 pruebas en
  tres versiones de Python, ejecuta el scraper original y, si todo sale bien en `main`, publica la
  aplicación en **Render** y comprueba que quedó funcionando.

**¿Qué es el ISBN?** Es el *International Standard Book Number*, un código de 13 dígitos que
identifica una edición específica de un libro (aparece al lado del código de barras). Buscar por
ISBN nos asegura comparar la misma edición en todas las tiendas. Si se busca por título, salen todas
las ediciones y cada una tiene un precio diferente.

## 2. Arquitectura y flujo DevOps

```mermaid
flowchart LR
    dev["Desarrollador<br/>rama feature o develop"] -->|push o PR| gh["GitHub"]
    gh --> lint["Job lint<br/>ruff"]
    gh --> test["Job test<br/>pytest 3.12, 3.13 y 3.14"]
    gh --> scr["Job scraping<br/>Actividad1.py"]
    lint --> dep{"¿Rama main<br/>y todo bien?"}
    test --> dep
    dep -->|sí| hook["Job deploy<br/>Deploy Hook"]
    hook --> render["Render<br/>instala y arranca la app"]
    render --> smoke["Job smoke-test<br/>revisa /health"]
```

| Parte | Herramienta | Para qué la usamos |
|---|---|---|
| Extracción | BeautifulSoup4, API VTEX, Selenium y Scrapy | Sacar títulos, precios y enlaces |
| Datos | pandas | Limpiar precios, filtrar y calcular estadísticas |
| Aplicación | FastAPI, Jinja2 y Uvicorn | Página web y API con documentación Swagger |
| Calidad | ruff, pytest y pytest-cov | Revisión de estilo, pruebas y cobertura |
| CI/CD | GitHub Actions | Automatizar revisión, pruebas, despliegue y verificación |
| Nube | Render (plan gratuito) | Publicar la aplicación con HTTPS |

## 3. Estructura del proyecto

| Archivo o carpeta | Contenido |
|---|---|
| `.github/workflows/ci-cd.yml` | Pipeline CI/CD con comentarios en cada paso |
| `app/config.py` | Configuración por variables de entorno |
| `app/datos.py` | Carga del CSV, filtros y estadísticas |
| `app/main.py` | Aplicación FastAPI (página web y API) |
| `app/scraper.py` | Scraping en vivo con BeautifulSoup4 y la API VTEX |
| `app/templates/` y `app/static/` | Plantilla HTML y estilos |
| `tests/` | 37 pruebas y archivos de ejemplo en HTML y JSON |
| `docs/` | Informe (Word y PDF) y capturas de pantalla |
| `Gomez_Nolberto_Mesa_Andres_Actividad_EA3.ipynb` | Notebook de entrega con el código ejecutado |
| `Actividad1.py` | Scraper de la EA1 y EA2 (BeautifulSoup4, Selenium y Scrapy) |
| `Gomez_Nolberto_Analizando_EA1.csv` | Dataset generado en la EA1 y EA2 |
| `render.yaml` | Configuración del servicio en Render |
| `requirements.txt` | Librerías de la aplicación |
| `requirements-dev.txt` | Librerías de la aplicación más las de pruebas |
| `requirements-scraping.txt` | Librerías para correr `Actividad1.py` |
| `pyproject.toml` | Configuración de pytest, ruff y coverage |

## 4. Instalación

Se necesita **Python 3.12 o superior** (nosotros usamos 3.14) y **Git**.

```bash
git clone https://github.com/AndresDMO/EA3_Programacion_Analitica_Datos.git
```

```bash
cd EA3_Programacion_Analitica_Datos
```

Crear y activar un entorno virtual en Linux o macOS:

```bash
python -m venv .venv && source .venv/bin/activate
```

En Windows (PowerShell):

```bash
python -m venv .venv; .venv\Scripts\Activate.ps1
```

Instalar las librerías de la aplicación y de las pruebas:

```bash
pip install -r requirements-dev.txt
```

Si también se quiere correr el scraper completo de la EA1 y EA2 (necesita Google Chrome):

```bash
pip install -r requirements-scraping.txt
```

## 5. Uso

### 5.1 Correr la aplicación en el computador

```bash
uvicorn app.main:app --reload
```

| Dirección | Qué muestra |
|---|---|
| http://127.0.0.1:8000/ | Página principal: libro analizado, resumen por tienda, dataset con filtros y búsqueda en vivo |
| http://127.0.0.1:8000/docs | Documentación de la API (Swagger) |
| http://127.0.0.1:8000/health | Estado del servicio (lo usan Render y el pipeline) |

![Página principal](docs/capturas/01_pagina_principal.png)

### 5.2 Rutas de la API

| Método | Ruta | Parámetros | Respuesta |
|---|---|---|---|
| GET | `/health` | Ninguno | `status`, `version`, `env`, `commit`, `dataset_disponible`, `scraping_en_vivo` |
| GET | `/api/libros` | `tienda` y `criterio` (opcionales) | Registros del dataset filtrados |
| GET | `/api/estadisticas` | Ninguno | Mínimo, máximo y promedio por tienda y mejor oferta del ISBN |
| GET | `/api/buscar` | `q` (entre 2 y 100 caracteres) | Resultados en tiempo real de las tres tiendas (error 503 si no hay conexión) |

Ejemplos:

```bash
curl "http://127.0.0.1:8000/api/libros?tienda=Panamericana&criterio=9786287737433"
```

```bash
curl "http://127.0.0.1:8000/api/buscar?q=La%20casa%20de%20los%20espiritus"
```

![Búsqueda en vivo](docs/capturas/03_busqueda_en_vivo.png)

### 5.3 Variables de entorno

| Variable | Valor por defecto | Para qué sirve |
|---|---|---|
| `APP_ENV` | `development` | Nombre del entorno (en Render es `production`) |
| `APP_VERSION` | `1.0.0` | Versión que se muestra en `/health` y en la página |
| `DATASET_PATH` | `Gomez_Nolberto_Analizando_EA1.csv` | Ruta del CSV |
| `ENABLE_LIVE_SCRAPING` | `true` | Activa o desactiva `/api/buscar` |
| `SCRAPER_TIMEOUT` | `10` | Segundos máximos de espera por tienda |
| `RENDER_GIT_COMMIT` | `local` | Render la pone sola con el commit que está publicado |

### 5.4 Correr el scraper original (EA1 y EA2)

```bash
python Actividad1.py
```

Genera `Gomez_Nolberto_Analizando_EA1.csv` con los resultados de BeautifulSoup4, Selenium y Scrapy y
muestra cuánto tardó cada herramienta.

## 6. Pruebas automatizadas

```bash
pytest --cov=app --cov-report=term-missing
```

```bash
ruff check .
```

| Archivo | Tipo | Qué revisa |
|---|---|---|
| `tests/test_scraper.py` | Unitarias | Limpieza de precios en varios formatos, lectura del JSON de VTEX y del HTML de BuscaLibre con archivos de ejemplo, unión de tiendas y errores de conexión |
| `tests/test_datos.py` | Unitarias | Columnas del CSV, enlaces completos, filtros, estadísticas y mejor oferta |
| `tests/test_api.py` | Integración | Todas las rutas con `TestClient`, variables de entorno, búsqueda simulada, error 503 y validación de parámetros |

Las pruebas **no necesitan internet**, porque simulamos las respuestas de las tiendas. Así el pipeline
no falla si una tienda cambia o está caída. Resultado actual: **37 pruebas exitosas y 99 % de cobertura**.

![Resultado de pytest](docs/capturas/06_pruebas_pytest.png)

## 7. Automatización con GitHub Actions

El pipeline está en [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) y cada paso tiene
comentarios que explican qué hace.

### 7.1 Cuándo se ejecuta

| Evento | Cuándo | Qué corre |
|---|---|---|
| `push` | En cualquier rama | lint, test y scraping (y además deploy y smoke-test si la rama es `main`) |
| `pull_request` | PR hacia `main` o `develop` | lint, test y scraping (nunca despliega) |
| `workflow_dispatch` | Botón **Run workflow** en la pestaña Actions | Lo mismo que un push en la rama elegida |

Con `concurrency` se cancelan las ejecuciones viejas de la misma rama, y con
`permissions: contents: read` el pipeline solo tiene permiso de lectura.

### 7.2 Jobs

| Número | Job | Depende de | Qué hace | Si falla |
|---|---|---|---|---|
| 1 | **lint** | Ninguno | Instala Python 3.14 y ruff y ejecuta `ruff check .` | No se despliega |
| 2 | **test** (Python 3.12, 3.13 y 3.14) | Ninguno | Instala `requirements-dev.txt`, corre pytest con cobertura mínima del 80 %, publica un resumen y guarda los reportes como artefactos | No se despliega |
| 3 | **scraping** | Ninguno | Instala `requirements-scraping.txt`, revisa la sintaxis, ejecuta `Actividad1.py`, revisa que el CSV tenga filas y lo guarda como artefacto | Solo avisa, porque depende de páginas externas |
| 4 | **deploy** | lint y test | Solo en `main`. Envía un POST al Deploy Hook de Render guardado en el secreto `RENDER_DEPLOY_HOOK_URL` | La ejecución queda en rojo |
| 5 | **smoke-test** | deploy | Consulta `RENDER_APP_URL/health` cada 30 segundos (hasta 15 minutos) hasta que el commit publicado sea el del push, y luego prueba `/` y `/api/estadisticas` | La ejecución queda en rojo |

### 7.3 Cómo ver y ejecutar el pipeline

1. Entrar a la pestaña **Actions** del repositorio.
2. Seleccionar **CI/CD - Comparador de precios (FastAPI + Render)**.
3. Abrir una ejecución para ver cada job, sus registros y el **Summary** con la tabla de pruebas y
   los artefactos.
4. Para lanzarlo a mano: **Run workflow**, elegir la rama y confirmar.

![Ejecución del pipeline en GitHub Actions](docs/capturas/07_actions_pipeline.png)

![Resumen de la ejecución](docs/capturas/08_actions_resumen.png)

## 8. Despliegue en Render

### 8.1 Pasos para crear el servicio (solo una vez)

1. Crear una cuenta en <https://render.com> con **Sign in with GitHub**, usando la cuenta dueña del
   repositorio.
2. En el panel, ir a **New** y luego **Blueprint** y escoger el repositorio
   `EA3_Programacion_Analitica_Datos`. Render lee el archivo [`render.yaml`](render.yaml) y propone
   el servicio `comparador-precios-libros`.
3. Confirmar con **Apply**. El primer despliegue tarda unos minutos y al final aparece la URL
   pública.
4. En el servicio, ir a **Settings**, buscar **Deploy Hook** y copiar la dirección. Esta dirección es
   privada y no se debe poner en el código.
5. En GitHub, ir a **Settings**, **Secrets and variables**, **Actions**:
   - En **Secrets**, crear `RENDER_DEPLOY_HOOK_URL` con la dirección del paso 4.
   - En **Variables**, crear `RENDER_APP_URL` con la URL pública, sin `/` al final.
6. Hacer un push o merge a `main` (o usar **Run workflow**). El job **deploy** inicia el despliegue y
   **smoke-test** revisa que la nueva versión responda.

### 8.2 Configuración del servicio

| Parámetro | Valor | Por qué |
|---|---|---|
| Python | 3.14.10 (`PYTHON_VERSION`) | Es la misma versión que probamos en el pipeline |
| Comando de construcción | `pip install -r requirements.txt` | Solo instala lo que necesita la aplicación |
| Comando de inicio | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` | Render asigna el puerto en `$PORT` |
| Health check | `/health` | Render solo publica la versión si esta ruta responde bien |
| Plan | Free | El servicio se suspende si pasan 15 minutos sin visitas; la primera visita tarda cerca de un minuto |

Las variables de entorno están en `render.yaml`: `APP_ENV=production`, `APP_VERSION=1.0.0`,
`DATASET_PATH`, `ENABLE_LIVE_SCRAPING=true` y `SCRAPER_TIMEOUT=10`. Se pueden cambiar desde
**Environment** en Render sin tocar el código.

### 8.3 Secretos y variables en GitHub

| Nombre | Tipo | Lo usa | Contenido |
|---|---|---|---|
| `RENDER_DEPLOY_HOOK_URL` | Secreto | job `deploy` | Dirección privada del Deploy Hook |
| `RENDER_APP_URL` | Variable | job `smoke-test` | URL pública del servicio |

Aplicación publicada: <https://comparador-precios-libros.onrender.com> (estado en
<https://comparador-precios-libros.onrender.com/health>)

![Servicio en Render](docs/capturas/09_render_servicio.png)

![Aplicación en producción](docs/capturas/10_app_en_produccion.png)

## 9. Flujo de trabajo con Git

Usamos tres tipos de ramas:

- `main`: la versión publicada. Cada cambio que llega aquí se despliega en Render.
- `develop`: donde juntamos el trabajo del equipo. El pipeline corre en cada push.
- `feature/nombre-tarea`: una rama para cada tarea nueva.

Pasos que seguimos:

1. Crear la rama: `git checkout -b feature/nombre-tarea develop`.
2. Hacer commits pequeños con prefijos como `feat:`, `fix:`, `test:`, `ci:` o `docs:`.
3. Subir la rama con `git push -u origin feature/nombre-tarea`. El pipeline corre lint y pruebas.
4. Abrir un **Pull Request** hacia `develop`. El compañero lo revisa y se une solo si el pipeline
   está en verde.
5. Para publicar, se hace un PR de `develop` a `main`. Al unirlo se despliega en Render.

## 10. Resultados y entregables

- Aplicación FastAPI con 5 rutas, página web y documentación Swagger.
- 37 pruebas automatizadas con 99 % de cobertura de la carpeta `app/`, en Python 3.12, 3.13 y 3.14.
- Pipeline de 5 jobs: lint, pruebas, scraping, despliegue y verificación en producción.
- Despliegue en Render controlado por GitHub Actions con Deploy Hook y variables de entorno.
- En el dataset de la EA1 y EA2 el ISBN 9786287737433 estaba a **$92.000 COP** en Panamericana y
  Librería Nacional. En la búsqueda en vivo del 29 de noviembre de 2026 el mismo libro apareció a
  **$64.400 COP** en las dos tiendas.

Entregables (con el formato `Apellido_Nombre_Actividad_EA3`):

- Informe: [`docs/Gomez_Nolberto_Mesa_Andres_Actividad_EA3.docx`](docs/Gomez_Nolberto_Mesa_Andres_Actividad_EA3.docx) y [PDF](docs/Gomez_Nolberto_Mesa_Andres_Actividad_EA3.pdf)
- Jupyter: [`Gomez_Nolberto_Mesa_Andres_Actividad_EA3.ipynb`](Gomez_Nolberto_Mesa_Andres_Actividad_EA3.ipynb), con el
  dataset, la lógica de la aplicación, las pruebas, el pipeline y la verificación del servicio en
  Render, ya ejecutado.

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
