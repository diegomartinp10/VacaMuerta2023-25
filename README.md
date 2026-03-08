# Sistema de analisis operativo de produccion y completacion en Vaca Muerta con datos publicos

Aplicacion web en Python orientada a oil & gas analytics para visualizar, analizar y comparar produccion y completacion de pozos no convencionales en Argentina, con foco en Vaca Muerta.

## Objetivo

Construir un proyecto simple de ejecutar, facil de mostrar en CV o entrevistas, y con una arquitectura modular que separe ingestion, limpieza, validacion, metricas, insights y visualizacion.

La app esta pensada para casos de uso de:

- produccion
- operaciones
- completacion
- facilities
- comparacion entre operadores

## Stack

- Python 3.11
- Streamlit
- pandas
- plotly
- requests
- openpyxl
- python-dotenv
- pytest

## Caracteristicas principales

- Sidebar con filtros por operador, cuenca, area/yacimiento, provincia, tipo de recurso y rango de fechas.
- Resumen ejecutivo con KPIs operativos.
- Analisis de produccion de petroleo y gas.
- Analisis de completacion con fracturas y metros de rama horizontal.
- Comparacion entre operadores.
- Hallazgos automaticos basados en reglas simples.
- Capa de ingestion desacoplada de la interfaz.
- Fallback automatico a CSV local de ejemplo.
- Alertas visuales cuando una grafica usa datos incompletos.

## Estructura del proyecto

```text
project/
  app.py
  requirements.txt
  README.md
  .gitignore
  .env.example
  data/
    raw/
      vaca_muerta_operaciones_sample.csv
    processed/
      .gitkeep
      operational_dataset.csv
  src/
    __init__.py
    config.py
    data_loader.py
    data_cleaning.py
    data_validation.py
    metrics.py
    insights.py
    charts.py
    utils.py
    ui.py
  pages/
    1_Resumen.py
    2_Produccion.py
    3_Completacion.py
    4_Comparacion_operadores.py
  tests/
    test_metrics.py
    test_data_cleaning.py
```

## Arquitectura

- `src/config.py`: configuracion general, rutas, aliases de columnas y esquema canonico.
- `src/data_loader.py`: carga datasets desde URL o archivo local, con cache y fallback.
- `src/data_cleaning.py`: normalizacion de columnas, tipos y fechas.
- `src/data_validation.py`: validacion de esquema y chequeos de completitud.
- `src/metrics.py`: KPIs y agregaciones de negocio.
- `src/insights.py`: hallazgos automaticos por reglas.
- `src/charts.py`: construccion de figuras Plotly.
- `src/ui.py`: layout comun, estilos y sidebar de filtros.

## Instalacion paso a paso

1. Crear un entorno virtual:

```bash
python -m venv .venv
```

2. Activarlo:

```bash
.venv\Scripts\activate
```

3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

4. Crear archivo `.env` a partir de `.env.example` si queres cambiar la fuente de datos.

## Como correr la app

```bash
streamlit run app.py
```

La app intentara cargar, en este orden:

1. `data/processed/operational_dataset.csv` si existe
2. una URL remota definida por variable de entorno
3. `data/raw/vaca_muerta_operaciones_sample.csv` como fallback

El repositorio ya incluye `data/processed/operational_dataset.csv`, listo para usar en despliegues cloud sin depender de los CSV crudos grandes.

## Variables de entorno

Variables opcionales definidas en `.env.example`:

- `VM_PRIMARY_DATASET`: ruta a un CSV/XLSX ya procesado
- `VM_PRIMARY_DATASET_URL`: URL remota para descargar dataset operativo
- `VM_SAMPLE_DATASET`: ruta del dataset mock de fallback

## Datos de ejemplo y reemplazo por fuente real

El repositorio incluye un CSV minimo en `data/raw/vaca_muerta_operaciones_sample.csv` para que la app abra sin depender de una fuente externa.

Si mas adelante queres conectar datos reales:

- guarda un dataset procesado con el esquema canonico en `data/processed/operational_dataset.csv`, o
- configura `VM_PRIMARY_DATASET_URL` en tu `.env`

Las columnas canonicas se centralizan en `src/config.py`.

## Deploy en Streamlit Community Cloud

La version actual del repositorio ya esta preparada para desplegarse sin archivos locales adicionales:

1. Crear una nueva app en Streamlit Community Cloud.
2. Seleccionar el repositorio y la rama `main`.
3. Usar `app.py` como entrypoint.
4. En `Advanced settings`, elegir Python `3.11` para mantener paridad con el entorno de desarrollo.
5. Desplegar.

Notas:

- No hace falta `packages.txt` porque la app no requiere dependencias de sistema fuera de Python.
- No hace falta configurar secretos para la version actual, porque el dataset procesado ya viaja dentro del repo.
- Si mas adelante queres consumir una URL remota, podes cargar `VM_PRIMARY_DATASET_URL` como secreto o variable de entorno segun la plataforma.

## Deploy en Render

El repositorio tambien queda preparado para desplegarse en Render con configuracion declarativa:

- [render.yaml](./render.yaml) define el servicio web, el comando de build, el comando de arranque y el health check.
- [.python-version](./.python-version) fija Python `3.11`, alineado con el proyecto.
- La app escucha en `0.0.0.0:$PORT`, que es el formato esperado por Render para servicios web.

Pasos:

1. En Render, entrar a `New +` -> `Blueprint`.
2. Conectar este repositorio.
3. Confirmar el servicio `vaca-muerta-analytics`.
4. Crear el deploy.

Si preferis crear el servicio manualmente en lugar de usar Blueprint:

- Runtime: `Python`
- Build Command: `pip install -r requirements.txt`
- Start Command: `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true`
- Health Check Path: `/_stcore/health`

La version actual no necesita secretos ni discos persistentes para correr en Render.

## Tests

Ejecutar:

```bash
pytest
```

Cobertura actual:

- limpieza y normalizacion de columnas
- normalizacion de fechas
- agregaciones mensuales
- KPIs ejecutivos

## Ideas futuras

- integracion directa con fuentes publicas de produccion y fracturas de Argentina
- pipeline de transformacion incremental a `data/processed/`
- mapas de actividad por area o provincia
- alertas automaticas por caidas de produccion o desvio operativo
- refresh programado
- exportacion de reportes PDF o Excel
- segmentacion por pozo, pad o proyecto

## Estado actual

La aplicacion ya es funcional con un dataset procesado integrado en el repo y queda lista para mostrar en CV, entrevistas o desplegar directamente en Streamlit Community Cloud.
