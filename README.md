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

La aplicacion ya es funcional con datos mock y esta lista para evolucionar hacia una version conectada a datasets publicos reales.
