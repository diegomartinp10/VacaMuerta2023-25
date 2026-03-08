from __future__ import annotations

import pandas as pd

from src.config import DISPLAY_NAMES, REQUIRED_COLUMNS


class DataSchemaError(RuntimeError):
    """Raised when the input dataset does not match the expected schema."""


def collect_missing_columns(dataframe: pd.DataFrame, required_columns: list[str]) -> list[str]:
    return [column for column in required_columns if column not in dataframe.columns]


def validate_schema(dataframe: pd.DataFrame, required_columns: list[str] | None = None) -> None:
    expected_columns = required_columns or REQUIRED_COLUMNS
    missing_columns = collect_missing_columns(dataframe, expected_columns)

    if missing_columns:
        display_names = [DISPLAY_NAMES.get(column, column) for column in missing_columns]
        raise DataSchemaError(
            "Faltan columnas requeridas en el dataset operativo: " + ", ".join(display_names)
        )


def build_incomplete_data_warnings(
    dataframe: pd.DataFrame,
    required_columns: list[str],
    visualization_name: str,
) -> list[str]:
    warnings: list[str] = []

    missing_columns = collect_missing_columns(dataframe, required_columns)
    if missing_columns:
        missing_labels = [DISPLAY_NAMES.get(column, column) for column in missing_columns]
        warnings.append(
            f"{visualization_name}: faltan columnas requeridas ({', '.join(missing_labels)})."
        )

    for column in required_columns:
        if column not in dataframe.columns:
            continue
        null_count = int(dataframe[column].isna().sum())
        if null_count > 0:
            warnings.append(
                f"{visualization_name}: {null_count} registros no tienen {DISPLAY_NAMES.get(column, column)}."
            )

    return warnings
