from __future__ import annotations

import re
import unicodedata

import pandas as pd

from src.config import COLUMN_ALIASES, NUMERIC_COLUMNS


def normalize_column_name(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    normalized = normalized.encode("ascii", "ignore").decode("ascii")
    normalized = normalized.strip().lower()
    normalized = re.sub(r"[^a-z0-9]+", "_", normalized)
    normalized = re.sub(r"_+", "_", normalized).strip("_")
    return normalized


def clean_column_names(dataframe: pd.DataFrame) -> pd.DataFrame:
    renamed_columns = {column: normalize_column_name(column) for column in dataframe.columns}
    return dataframe.rename(columns=renamed_columns)


def standardize_operational_schema(dataframe: pd.DataFrame) -> pd.DataFrame:
    rename_map: dict[str, str] = {}
    for canonical_name, aliases in COLUMN_ALIASES.items():
        if canonical_name in dataframe.columns:
            continue
        for alias in aliases:
            if alias in dataframe.columns:
                rename_map[alias] = canonical_name
                break

    return dataframe.rename(columns=rename_map)


def normalize_dates(dataframe: pd.DataFrame, date_column: str = "fecha") -> pd.DataFrame:
    normalized_df = dataframe.copy()

    if date_column in normalized_df.columns:
        normalized_df[date_column] = pd.to_datetime(normalized_df[date_column], errors="coerce")

    if date_column not in normalized_df.columns or normalized_df[date_column].isna().all():
        if {"anio", "mes"}.issubset(normalized_df.columns):
            normalized_df[date_column] = pd.to_datetime(
                {
                    "year": pd.to_numeric(normalized_df["anio"], errors="coerce"),
                    "month": pd.to_numeric(normalized_df["mes"], errors="coerce"),
                    "day": 1,
                },
                errors="coerce",
            )

    return normalized_df


def coerce_numeric_columns(dataframe: pd.DataFrame, numeric_columns: list[str] | None = None) -> pd.DataFrame:
    normalized_df = dataframe.copy()
    target_columns = numeric_columns or NUMERIC_COLUMNS

    for column in target_columns:
        if column in normalized_df.columns:
            normalized_df[column] = pd.to_numeric(normalized_df[column], errors="coerce")

    return normalized_df
