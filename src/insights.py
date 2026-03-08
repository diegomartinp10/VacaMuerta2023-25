from __future__ import annotations

import pandas as pd

from src.metrics import build_area_summary, build_monthly_operator_summary, build_monthly_summary, build_operator_summary
from src.utils import format_compact_number


def _find_operator_with_highest_growth(dataframe: pd.DataFrame) -> str | None:
    monthly_operator = build_monthly_operator_summary(dataframe, metric="prod_pet")
    if monthly_operator.empty:
        return None

    growth_df = monthly_operator.sort_values(["empresa", "fecha"]).copy()
    growth_df["crecimiento"] = growth_df.groupby("empresa")["prod_pet"].diff()
    growth_df = growth_df[growth_df["crecimiento"].notna()]
    if growth_df.empty:
        return None

    top_growth = growth_df.sort_values("crecimiento", ascending=False).iloc[0]
    return (
        f"El operador con mayor crecimiento mensual de petroleo es {top_growth['empresa']} "
        f"en {top_growth['fecha']:%Y-%m}, con {format_compact_number(top_growth['crecimiento'], ' bbl')}."
    )


def _find_top_area(dataframe: pd.DataFrame) -> str | None:
    area_summary = build_area_summary(dataframe)
    if area_summary.empty:
        return None

    top_area = area_summary.iloc[0]
    return (
        f"El area con mayor produccion acumulada de petroleo es {top_area['areayacimiento']} "
        f"con {format_compact_number(top_area['prod_pet'], ' bbl')}."
    )


def _find_worst_period(dataframe: pd.DataFrame) -> str | None:
    monthly_summary = build_monthly_summary(dataframe)
    if monthly_summary.empty or "prod_pet" not in monthly_summary.columns or len(monthly_summary) < 2:
        return None

    variation_df = monthly_summary.sort_values("fecha").copy()
    variation_df["variacion"] = variation_df["prod_pet"].diff()
    variation_df = variation_df.dropna(subset=["variacion"])
    if variation_df.empty:
        return None

    worst_period = variation_df.sort_values("variacion", ascending=True).iloc[0]
    if worst_period["variacion"] >= 0:
        return None

    return (
        f"La caida mas fuerte de petroleo se observa en {worst_period['fecha']:%Y-%m}, "
        f"con {format_compact_number(worst_period['variacion'], ' bbl')} respecto del mes previo."
    )


def _describe_completion_relationship(dataframe: pd.DataFrame) -> str | None:
    required_columns = {"cantidad_fracturas", "longitud_rama_horizontal_m", "prod_pet"}
    if dataframe.empty or not required_columns.issubset(dataframe.columns):
        return None

    completion_df = dataframe[list(required_columns)].dropna()
    if len(completion_df) < 3:
        return None

    fractures_corr = completion_df["cantidad_fracturas"].corr(completion_df["prod_pet"])
    lateral_corr = completion_df["longitud_rama_horizontal_m"].corr(completion_df["prod_pet"])

    messages: list[str] = []
    if pd.notna(fractures_corr):
        qualifier = "positiva" if fractures_corr >= 0.35 else "debil"
        messages.append(f"fracturas vs petroleo {qualifier} (corr={fractures_corr:.2f})")

    if pd.notna(lateral_corr):
        qualifier = "positiva" if lateral_corr >= 0.35 else "debil"
        messages.append(f"rama horizontal vs petroleo {qualifier} (corr={lateral_corr:.2f})")

    if not messages:
        return None

    return "La intensidad de completacion muestra una relacion " + " y ".join(messages) + "."


def _describe_operator_leadership(dataframe: pd.DataFrame) -> str | None:
    operator_summary = build_operator_summary(dataframe)
    if operator_summary.empty:
        return None

    leader = operator_summary.iloc[0]
    return (
        f"El operador lider por produccion acumulada de petroleo es {leader['empresa']} "
        f"con {format_compact_number(leader['prod_pet'], ' bbl')}."
    )


def generate_operational_insights(dataframe: pd.DataFrame) -> list[str]:
    rules = [
        _describe_operator_leadership,
        _find_operator_with_highest_growth,
        _find_top_area,
        _find_worst_period,
        _describe_completion_relationship,
    ]

    insights: list[str] = []
    for rule in rules:
        result = rule(dataframe)
        if result:
            insights.append(result)

    return insights
