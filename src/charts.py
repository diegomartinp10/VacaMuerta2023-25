from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.config import THEME


METRIC_META = {
    "prod_pet": {"label": "Petroleo", "unit": "bbl", "format": ":,.0f"},
    "prod_gas": {"label": "Gas", "unit": "m3", "format": ":,.0f"},
    "cantidad_fracturas": {"label": "Fracturas", "unit": "", "format": ":,.0f"},
    "longitud_rama_horizontal_m": {"label": "Rama horizontal", "unit": "m", "format": ":,.0f"},
}


def _metric_label(metric: str) -> str:
    return METRIC_META.get(metric, {}).get("label", metric.replace("_", " ").title())


def _metric_unit(metric: str) -> str:
    unit = METRIC_META.get(metric, {}).get("unit", "")
    return f" {unit}" if unit else ""


def _metric_format(metric: str) -> str:
    return METRIC_META.get(metric, {}).get("format", ":,.0f")


def apply_figure_style(figure):
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0, 0, 0, 0)",
        plot_bgcolor=THEME["surface_alt"],
        font={"family": "IBM Plex Sans, Segoe UI, sans-serif", "color": THEME["text"]},
        legend_title_text="",
        title={"x": 0.02, "font": {"size": 18, "color": THEME["text"]}},
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.18,
            "x": 0,
            "xanchor": "left",
            "font": {"size": 12, "color": THEME["text"]},
        },
        hoverlabel={
            "bgcolor": "#10263d",
            "bordercolor": "#274b6d",
            "font": {
                "color": "#f8fbff",
                "size": 13,
                "family": "IBM Plex Sans, Segoe UI, sans-serif",
            },
            "align": "left",
            "namelength": -1,
        },
        margin={"l": 12, "r": 12, "t": 80, "b": 88},
    )
    figure.update_xaxes(showgrid=False, linecolor=THEME["grid"], tickfont={"color": THEME["muted"]})
    figure.update_yaxes(gridcolor=THEME["grid"], zeroline=False, tickfont={"color": THEME["muted"]})
    return figure


def create_time_series_chart(
    dataframe: pd.DataFrame,
    metric: str,
    title: str,
    color: str,
):
    if dataframe.empty or not {"fecha", metric}.issubset(dataframe.columns):
        return None

    figure = px.line(
        dataframe,
        x="fecha",
        y=metric,
        markers=True,
        title=title,
        color_discrete_sequence=[color],
    )
    figure.update_layout(hovermode="x unified")
    figure.update_traces(
        line={"width": 3},
        marker={"size": 7},
        hovertemplate=(
            "<b>%{x|%b %Y}</b><br>"
            + f"{_metric_label(metric)}: "
            + "%{y"
            + _metric_format(metric)
            + "}"
            + _metric_unit(metric)
            + "<extra></extra>"
        ),
    )
    return apply_figure_style(figure)


def create_operator_bar_chart(dataframe: pd.DataFrame, metric: str, title: str):
    if dataframe.empty or not {"empresa", metric}.issubset(dataframe.columns):
        return None

    chart_df = dataframe.sort_values(metric, ascending=False).head(10).sort_values(metric, ascending=True)
    figure = px.bar(
        chart_df,
        x=metric,
        y="empresa",
        orientation="h",
        title=title,
        color=metric,
        color_continuous_scale=[[0, THEME["secondary"]], [1, THEME["primary"]]],
    )
    figure.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            + f"{_metric_label(metric)}: "
            + "%{x"
            + _metric_format(metric)
            + "}"
            + _metric_unit(metric)
            + "<extra></extra>"
        )
    )
    figure.update_layout(coloraxis_showscale=False, height=max(360, len(chart_df) * 52))
    return apply_figure_style(figure)


def create_area_bar_chart(dataframe: pd.DataFrame, metric: str, title: str):
    if dataframe.empty or not {"areayacimiento", metric}.issubset(dataframe.columns):
        return None

    chart_df = dataframe.sort_values(metric, ascending=False).head(10).sort_values(metric, ascending=True)
    figure = px.bar(
        chart_df,
        x=metric,
        y="areayacimiento",
        orientation="h",
        title=title,
        color=metric,
        color_continuous_scale=[[0, "#8fa6bd"], [1, THEME["primary"]]],
    )
    figure.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            + f"{_metric_label(metric)}: "
            + "%{x"
            + _metric_format(metric)
            + "}"
            + _metric_unit(metric)
            + "<extra></extra>"
        )
    )
    figure.update_layout(coloraxis_showscale=False, height=max(360, len(chart_df) * 52))
    return apply_figure_style(figure)


def create_completion_scatter_chart(
    dataframe: pd.DataFrame,
    x_column: str,
    title: str,
):
    required_columns = {"empresa", "areayacimiento", "prod_pet", x_column}
    if dataframe.empty or not required_columns.issubset(dataframe.columns):
        return None

    figure = px.scatter(
        dataframe,
        x=x_column,
        y="prod_pet",
        color="empresa",
        custom_data=["empresa", "areayacimiento"],
        size="prod_pet",
        title=title,
    )
    figure.update_traces(
        marker={"line": {"color": "#ffffff", "width": 1.2}, "opacity": 0.9},
        hovertemplate=(
            "<b>%{customdata[1]}</b><br>"
            "Operador: %{customdata[0]}<br>"
            + f"{_metric_label(x_column)}: "
            + "%{x"
            + _metric_format(x_column)
            + "}"
            + _metric_unit(x_column)
            + "<br>"
            + f"{_metric_label('prod_pet')}: "
            + "%{y"
            + _metric_format("prod_pet")
            + "}"
            + _metric_unit("prod_pet")
            + "<extra></extra>"
        ),
    )
    return apply_figure_style(figure)


def create_operator_comparison_chart(dataframe: pd.DataFrame):
    required_columns = {"empresa", "prod_pet", "prod_gas"}
    if dataframe.empty or not required_columns.issubset(dataframe.columns):
        return None

    top_df = dataframe.copy().head(10)
    figure = make_subplots(specs=[[{"secondary_y": True}]])
    figure.add_trace(
        go.Bar(
            name="Petroleo",
            x=top_df["empresa"],
            y=top_df["prod_pet"],
            marker_color=THEME["primary"],
            hovertemplate="<b>%{x}</b><br>Petroleo: %{y:,.0f} bbl<extra></extra>",
        ),
        secondary_y=False,
    )
    figure.add_trace(
        go.Scatter(
            name="Gas",
            x=top_df["empresa"],
            y=top_df["prod_gas"],
            mode="lines+markers",
            line={"width": 3, "color": THEME["accent"]},
            marker={"size": 8},
            hovertemplate="<b>%{x}</b><br>Gas: %{y:,.0f} m3<extra></extra>",
        ),
        secondary_y=True,
    )
    figure.update_layout(title="Comparacion de produccion por operador")
    figure.update_xaxes(tickangle=-18)
    figure.update_yaxes(title_text="Petroleo", secondary_y=False)
    figure.update_yaxes(title_text="Gas", secondary_y=True)
    return apply_figure_style(figure)


def create_operator_trend_chart(dataframe: pd.DataFrame, metric: str, title: str):
    required_columns = {"fecha", "empresa", metric}
    if dataframe.empty or not required_columns.issubset(dataframe.columns):
        return None

    figure = px.line(
        dataframe,
        x="fecha",
        y=metric,
        color="empresa",
        markers=True,
        title=title,
    )
    figure.update_layout(hovermode="closest")
    figure.update_traces(
        marker={"size": 7},
        hovertemplate=(
            "<b>%{fullData.name}</b><br>"
            "Periodo: %{x|%b %Y}<br>"
            + f"{_metric_label(metric)}: "
            + "%{y"
            + _metric_format(metric)
            + "}"
            + _metric_unit(metric)
            + "<extra></extra>"
        ),
    )
    return apply_figure_style(figure)
