from __future__ import annotations

import pandas as pd

from src.data_cleaning import clean_column_names, normalize_dates, standardize_operational_schema


def test_clean_column_names_normalizes_accents_and_case() -> None:
    dataframe = pd.DataFrame(columns=["Fecha Data", "Producción Gas", "Área/Yacimiento"])

    cleaned = clean_column_names(dataframe)

    assert list(cleaned.columns) == ["fecha_data", "produccion_gas", "area_yacimiento"]


def test_standardize_operational_schema_applies_known_aliases() -> None:
    dataframe = pd.DataFrame(
        {
            "empresa_informante": ["Operador A"],
            "yacimiento": ["Area 1"],
            "tipo_reservorio": ["SHALE"],
            "prod_pet": [100.0],
            "prod_gas": [50.0],
            "cuenca": ["NEUQUINA"],
            "provincia": ["Neuquen"],
            "fecha": ["2024-01-01"],
        }
    )

    standardized = standardize_operational_schema(dataframe)

    assert "empresa" in standardized.columns
    assert "areayacimiento" in standardized.columns
    assert "tipo_de_recurso" in standardized.columns


def test_normalize_dates_builds_date_from_year_and_month() -> None:
    dataframe = pd.DataFrame({"anio": [2024, 2024], "mes": [1, 2]})

    normalized = normalize_dates(dataframe)

    assert normalized["fecha"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-01", "2024-02-01"]
