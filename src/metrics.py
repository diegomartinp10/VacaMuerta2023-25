from __future__ import annotations

from typing import Any

import pandas as pd


def get_numeric_total(dataframe: pd.DataFrame, column: str) -> float | None:
    if column not in dataframe.columns:
        return None
    return float(dataframe[column].sum())


def get_numeric_mean(dataframe: pd.DataFrame, column: str) -> float | None:
    if column not in dataframe.columns or dataframe.empty:
        return None
    return float(dataframe[column].mean())


def _get_well_key(dataframe: pd.DataFrame) -> str | None:
    for column in ["idpozo", "sigla"]:
        if column in dataframe.columns:
            return column
    return None


def build_monthly_summary(dataframe: pd.DataFrame) -> pd.DataFrame:
    if dataframe.empty or "fecha" not in dataframe.columns:
        return pd.DataFrame()

    numeric_columns = [
        column
        for column in ["prod_pet", "prod_gas", "cantidad_fracturas", "longitud_rama_horizontal_m"]
        if column in dataframe.columns
    ]
    if not numeric_columns:
        return pd.DataFrame()

    monthly_df = dataframe.copy()
    monthly_df["fecha"] = monthly_df["fecha"].dt.to_period("M").dt.to_timestamp()

    return (
        monthly_df.groupby("fecha", dropna=False)[numeric_columns]
        .sum()
        .reset_index()
        .sort_values("fecha")
    )


def build_operator_summary(dataframe: pd.DataFrame) -> pd.DataFrame:
    if dataframe.empty or "empresa" not in dataframe.columns:
        return pd.DataFrame()

    numeric_columns = [
        column
        for column in ["prod_pet", "prod_gas", "cantidad_fracturas", "longitud_rama_horizontal_m"]
        if column in dataframe.columns
    ]
    if not numeric_columns:
        return pd.DataFrame()

    sort_column = "prod_pet" if "prod_pet" in numeric_columns else numeric_columns[0]

    return (
        dataframe.groupby("empresa", dropna=False)[numeric_columns]
        .sum()
        .reset_index()
        .sort_values(sort_column, ascending=False)
    )


def build_area_summary(dataframe: pd.DataFrame) -> pd.DataFrame:
    if dataframe.empty or "areayacimiento" not in dataframe.columns:
        return pd.DataFrame()

    numeric_columns = [
        column
        for column in ["prod_pet", "prod_gas", "cantidad_fracturas", "longitud_rama_horizontal_m"]
        if column in dataframe.columns
    ]
    if not numeric_columns:
        return pd.DataFrame()

    sort_column = "prod_pet" if "prod_pet" in numeric_columns else numeric_columns[0]

    return (
        dataframe.groupby("areayacimiento", dropna=False)[numeric_columns]
        .sum()
        .reset_index()
        .sort_values(sort_column, ascending=False)
    )


def build_well_level_dataset(dataframe: pd.DataFrame) -> pd.DataFrame:
    if dataframe.empty:
        return pd.DataFrame()

    well_key = _get_well_key(dataframe)
    fallback_group_columns = [column for column in ["empresa", "areayacimiento"] if column in dataframe.columns]
    group_keys: list[str]
    if well_key is None:
        if not fallback_group_columns:
            return pd.DataFrame()
        group_keys = fallback_group_columns
    else:
        group_keys = [well_key]

    aggregation: dict[str, str] = {}
    for column in ["empresa", "areayacimiento", "cuenca", "provincia", "tipo_de_recurso", "sigla"]:
        if column in dataframe.columns and column not in group_keys:
            aggregation[column] = "first"

    for column in ["prod_pet", "prod_gas"]:
        if column in dataframe.columns:
            aggregation[column] = "sum"

    if "cantidad_fracturas" in dataframe.columns:
        aggregation["cantidad_fracturas"] = "max"

    if "longitud_rama_horizontal_m" in dataframe.columns:
        aggregation["longitud_rama_horizontal_m"] = "max"

    well_df = dataframe.groupby(group_keys, dropna=False).agg(aggregation).reset_index()
    if well_key and well_key != "idpozo" and "idpozo" in dataframe.columns:
        well_df["idpozo"] = None

    return well_df


def build_completion_summary(dataframe: pd.DataFrame, group_column: str = "empresa") -> pd.DataFrame:
    well_df = build_well_level_dataset(dataframe)
    required_columns = {group_column, "cantidad_fracturas", "longitud_rama_horizontal_m"}
    if well_df.empty or not required_columns.issubset(well_df.columns):
        return pd.DataFrame()

    return (
        well_df.groupby(group_column, dropna=False)[["cantidad_fracturas", "longitud_rama_horizontal_m"]]
        .sum()
        .reset_index()
        .sort_values("cantidad_fracturas", ascending=False)
    )


def build_scatter_dataframe(dataframe: pd.DataFrame, x_column: str) -> pd.DataFrame:
    well_df = build_well_level_dataset(dataframe)
    required_columns = {"empresa", "areayacimiento", "prod_pet", x_column}
    if well_df.empty or not required_columns.issubset(well_df.columns):
        return pd.DataFrame()

    scatter_df = well_df[list(required_columns)].copy()
    return scatter_df[scatter_df[x_column].notna()].sort_values("prod_pet", ascending=False)


def build_monthly_operator_summary(dataframe: pd.DataFrame, metric: str = "prod_pet") -> pd.DataFrame:
    required_columns = {"fecha", "empresa", metric}
    if dataframe.empty or not required_columns.issubset(dataframe.columns):
        return pd.DataFrame()

    monthly_df = dataframe.copy()
    monthly_df["fecha"] = monthly_df["fecha"].dt.to_period("M").dt.to_timestamp()

    return (
        monthly_df.groupby(["fecha", "empresa"], dropna=False)[metric]
        .sum()
        .reset_index()
        .sort_values(["fecha", metric], ascending=[True, False])
    )


def compute_executive_kpis(dataframe: pd.DataFrame) -> dict[str, Any]:
    monthly_summary = build_monthly_summary(dataframe)
    operator_summary = build_operator_summary(dataframe)
    well_df = build_well_level_dataset(dataframe)

    latest_oil = monthly_summary["prod_pet"].iloc[-1] if "prod_pet" in monthly_summary.columns and not monthly_summary.empty else None
    previous_oil = monthly_summary["prod_pet"].iloc[-2] if "prod_pet" in monthly_summary.columns and len(monthly_summary) > 1 else None
    oil_variation_pct = None
    if latest_oil is not None and previous_oil not in (None, 0):
        oil_variation_pct = ((latest_oil - previous_oil) / previous_oil) * 100

    top_operator = operator_summary["empresa"].iloc[0] if not operator_summary.empty else None

    return {
        "petroleo_acumulado": get_numeric_total(dataframe, "prod_pet"),
        "gas_acumulado": get_numeric_total(dataframe, "prod_gas"),
        "promedio_mensual_petroleo": get_numeric_mean(monthly_summary, "prod_pet"),
        "variacion_mensual_petroleo_pct": oil_variation_pct,
        "operador_lider": top_operator,
        "fracturas_totales": get_numeric_total(well_df, "cantidad_fracturas"),
        "rama_horizontal_total_m": get_numeric_total(well_df, "longitud_rama_horizontal_m"),
        "operadores_activos": int(dataframe["empresa"].nunique()) if "empresa" in dataframe.columns else 0,
        "areas_activas": int(dataframe["areayacimiento"].nunique()) if "areayacimiento" in dataframe.columns else 0,
        "provincias_activas": int(dataframe["provincia"].nunique()) if "provincia" in dataframe.columns else 0,
    }


def build_ranking_table(dataframe: pd.DataFrame) -> pd.DataFrame:
    operator_summary = build_operator_summary(dataframe)
    if operator_summary.empty:
        return operator_summary

    ranking = operator_summary.copy().reset_index(drop=True)
    ranking.insert(0, "ranking", ranking.index + 1)
    return ranking
