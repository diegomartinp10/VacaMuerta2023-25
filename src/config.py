from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"


def _resolve_path(raw_value: str | None, default_path: Path) -> Path:
    if not raw_value:
        return default_path

    candidate = Path(raw_value)
    if candidate.is_absolute():
        return candidate

    return PROJECT_ROOT / candidate


APP_TITLE = "Sistema de analisis operativo de produccion y completacion en Vaca Muerta"
APP_SUBTITLE = (
    "Dashboard tecnico para explorar produccion, completacion y comparacion entre "
    "operadores con datos publicos."
)
APP_DESCRIPTION = (
    "Aplicacion orientada a operaciones, produccion y facilities para analizar "
    "pozos no convencionales en Argentina con foco en Vaca Muerta."
)

DISPLAY_NAMES = {
    "fecha": "Fecha",
    "empresa": "Operador",
    "cuenca": "Cuenca",
    "areayacimiento": "Area / yacimiento",
    "provincia": "Provincia",
    "tipo_de_recurso": "Tipo de recurso",
    "prod_pet": "Produccion de petroleo",
    "prod_gas": "Produccion de gas",
    "cantidad_fracturas": "Fracturas",
    "longitud_rama_horizontal_m": "Rama horizontal (m)",
    "ranking": "Ranking",
    "operadores_activos": "Operadores activos",
    "areas_activas": "Areas activas",
    "provincias_activas": "Provincias activas",
}

COLUMN_ALIASES = {
    "fecha": ["fecha", "periodo", "date", "fecha_data"],
    "empresa": ["empresa", "operador", "operator", "empresa_informante"],
    "cuenca": ["cuenca"],
    "areayacimiento": ["areayacimiento", "area", "yacimiento", "areapermisoconcesion"],
    "provincia": ["provincia"],
    "tipo_de_recurso": [
        "tipo_de_recurso",
        "tipo_recurso",
        "subtipo_reservorio",
        "tipo_reservorio",
    ],
    "prod_pet": ["prod_pet", "petroleo", "produccion_petroleo", "oil_production"],
    "prod_gas": ["prod_gas", "gas", "produccion_gas", "gas_production"],
    "cantidad_fracturas": ["cantidad_fracturas", "fracturas", "fracs", "stages"],
    "longitud_rama_horizontal_m": [
        "longitud_rama_horizontal_m",
        "rama_horizontal_m",
        "metros_rama_horizontal",
    ],
    "idpozo": ["idpozo", "id_pozo", "well_id"],
    "sigla": ["sigla", "pozo", "well_name"],
    "anio": ["anio", "year"],
    "mes": ["mes", "month"],
}

REQUIRED_COLUMNS = [
    "fecha",
    "empresa",
    "cuenca",
    "areayacimiento",
    "provincia",
    "prod_pet",
    "prod_gas",
]

OPTIONAL_COLUMNS = [
    "tipo_de_recurso",
    "cantidad_fracturas",
    "longitud_rama_horizontal_m",
    "idpozo",
    "sigla",
]

NUMERIC_COLUMNS = [
    "prod_pet",
    "prod_gas",
    "cantidad_fracturas",
    "longitud_rama_horizontal_m",
]

FILTER_COLUMNS = [
    "empresa",
    "cuenca",
    "areayacimiento",
    "provincia",
    "tipo_de_recurso",
]

LOCAL_PRODUCTION_PATTERNS = [
    "producci*-20*.csv",
]

LOCAL_COMPLETION_PATTERNS = [
    "datos-de-fractura*.csv",
]

VISUALIZATION_REQUIREMENTS = {
    "serie_petroleo": ["fecha", "prod_pet"],
    "serie_gas": ["fecha", "prod_gas"],
    "petroleo_por_operador": ["empresa", "prod_pet"],
    "gas_por_operador": ["empresa", "prod_gas"],
    "petroleo_por_area": ["areayacimiento", "prod_pet"],
    "gas_por_area": ["areayacimiento", "prod_gas"],
    "fracturas_vs_petroleo": ["empresa", "areayacimiento", "cantidad_fracturas", "prod_pet"],
    "rama_horizontal_vs_petroleo": [
        "empresa",
        "areayacimiento",
        "longitud_rama_horizontal_m",
        "prod_pet",
    ],
    "comparacion_operadores": ["empresa", "prod_pet", "prod_gas"],
    "tendencia_operadores": ["fecha", "empresa", "prod_pet"],
    "ranking_completacion": ["empresa", "cantidad_fracturas", "longitud_rama_horizontal_m"],
}

THEME = {
    "primary": "#193552",
    "secondary": "#5b7694",
    "accent": "#c88719",
    "background": "#eef3f7",
    "surface": "#ffffff",
    "surface_alt": "#f7fafc",
    "text": "#162434",
    "muted": "#5f7083",
    "grid": "#dbe3eb",
    "border": "#d3dce6",
    "sidebar": "#10263d",
    "sidebar_alt": "#163959",
    "success": "#2f7d5c",
}


@dataclass(frozen=True)
class AppSettings:
    primary_dataset_path: Path
    primary_dataset_url: str | None
    fallback_dataset_path: Path
    download_dir: Path


def get_settings() -> AppSettings:
    return AppSettings(
        primary_dataset_path=_resolve_path(
            os.getenv("VM_PRIMARY_DATASET"),
            PROCESSED_DATA_DIR / "operational_dataset.csv",
        ),
        primary_dataset_url=os.getenv("VM_PRIMARY_DATASET_URL"),
        fallback_dataset_path=_resolve_path(
            os.getenv("VM_SAMPLE_DATASET"),
            RAW_DATA_DIR / "vaca_muerta_operaciones_sample.csv",
        ),
        download_dir=PROCESSED_DATA_DIR / "downloads",
    )


SETTINGS = get_settings()
