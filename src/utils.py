from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.config import DISPLAY_NAMES
from src.data_validation import build_incomplete_data_warnings


def format_compact_number(value: float | int | None, suffix: str = "") -> str:
    if value is None or pd.isna(value):
        return "n/d"

    absolute_value = abs(float(value))
    if absolute_value >= 1_000_000:
        return f"{value / 1_000_000:.2f} M{suffix}"
    if absolute_value >= 1_000:
        return f"{value / 1_000:.1f} k{suffix}"
    return f"{value:,.0f}{suffix}".replace(",", ".")


def format_percent(value: float | None, empty_value: str = "Sin referencia") -> str:
    if value is None or pd.isna(value):
        return empty_value
    return f"{value:+.1f}%"


def format_date_range(dataframe: pd.DataFrame, date_column: str = "fecha") -> str:
    if date_column not in dataframe.columns or dataframe.empty or dataframe[date_column].isna().all():
        return "Sin fechas"

    min_date = dataframe[date_column].min()
    max_date = dataframe[date_column].max()
    return f"{min_date:%Y-%m} a {max_date:%Y-%m}"


def rename_for_display(dataframe: pd.DataFrame) -> pd.DataFrame:
    return dataframe.rename(columns=DISPLAY_NAMES)


def get_date_bounds(dataframe: pd.DataFrame, date_column: str = "fecha") -> tuple[date, date]:
    if date_column not in dataframe.columns or dataframe.empty or dataframe[date_column].isna().all():
        today = date.today()
        return today, today

    return dataframe[date_column].min().date(), dataframe[date_column].max().date()


def show_visualization_warnings(
    dataframe: pd.DataFrame,
    required_columns: list[str],
    visualization_name: str,
) -> None:
    warnings = build_incomplete_data_warnings(dataframe, required_columns, visualization_name)
    for warning in warnings:
        st.warning(warning)
