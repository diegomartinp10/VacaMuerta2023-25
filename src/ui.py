from __future__ import annotations

import html
from dataclasses import dataclass
from typing import Any

import pandas as pd
import streamlit as st

from src.config import APP_DESCRIPTION, APP_SUBTITLE, APP_TITLE, DISPLAY_NAMES, FILTER_COLUMNS, THEME
from src.data_loader import DataLoaderError, filter_operational_dataset, get_filter_values, load_operational_dataset
from src.utils import format_date_range, get_date_bounds, rename_for_display


@dataclass
class DashboardContext:
    raw_df: pd.DataFrame
    filtered_df: pd.DataFrame
    metadata: dict[str, Any]
    filters: dict[str, Any]


def configure_page(page_title: str) -> None:
    st.set_page_config(
        page_title=f"{page_title} | Vaca Muerta Analytics",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_styles()


def inject_styles() -> None:
    st.markdown(
        f"""
        <style>
            .stApp {{
                background:
                    radial-gradient(circle at top left, rgba(25, 53, 82, 0.06), transparent 26%),
                    linear-gradient(180deg, {THEME["background"]} 0%, #e8eef4 100%);
                color: {THEME["text"]};
                font-family: "Aptos", "IBM Plex Sans", "Segoe UI", sans-serif;
            }}

            [data-testid="stHeader"] {{
                background: transparent;
            }}

            [data-testid="stDecoration"] {{
                display: none;
            }}

            [data-testid="stToolbar"] {{
                right: 1rem;
                top: 0.75rem;
            }}

            .block-container {{
                max-width: 1480px;
                padding-top: 1.3rem;
                padding-bottom: 2.5rem;
                padding-left: 2rem;
                padding-right: 2rem;
            }}

            [data-testid="stAppViewContainer"] h1,
            [data-testid="stAppViewContainer"] h2,
            [data-testid="stAppViewContainer"] h3,
            [data-testid="stAppViewContainer"] h4 {{
                color: {THEME["text"]};
                letter-spacing: -0.02em;
            }}

            [data-testid="stAppViewContainer"] div[data-testid="stMarkdownContainer"] p {{
                color: {THEME["text"]};
                line-height: 1.55;
            }}

            [data-testid="stCaptionContainer"] p {{
                color: {THEME["muted"]} !important;
            }}

            [data-testid="stSidebar"] {{
                background: linear-gradient(180deg, {THEME["sidebar"]} 0%, {THEME["sidebar_alt"]} 100%);
                border-right: 1px solid rgba(255, 255, 255, 0.08);
            }}

            [data-testid="stSidebar"] * {{
                color: #f3f7fb;
            }}

            [data-testid="stSidebar"] h1,
            [data-testid="stSidebar"] h2,
            [data-testid="stSidebar"] h3,
            [data-testid="stSidebar"] h4,
            [data-testid="stSidebar"] label,
            [data-testid="stSidebar"] p,
            [data-testid="stSidebar"] span,
            [data-testid="stSidebar"] div {{
                color: #f3f7fb;
            }}

            [data-testid="stSidebarNav"] {{
                margin-bottom: 1.15rem;
            }}

            [data-testid="stSidebarNav"]::before {{
                content: "Vaca Muerta Analytics";
                display: block;
                margin: 0 0 0.85rem 0;
                color: rgba(255, 255, 255, 0.7);
                font-size: 0.78rem;
                font-weight: 700;
                letter-spacing: 0.12em;
                text-transform: uppercase;
            }}

            [data-testid="stSidebarNav"] a {{
                border-radius: 14px;
                margin: 0.14rem 0;
            }}

            [data-testid="stSidebarNav"] a:hover {{
                background: rgba(255, 255, 255, 0.08);
            }}

            [data-testid="stSidebar"] .st-emotion-cache-16txtl3,
            [data-testid="stSidebar"] .st-emotion-cache-10trblm {{
                color: #ffffff !important;
            }}

            [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{
                color: rgba(255, 255, 255, 0.92) !important;
                font-size: 0.82rem;
                font-weight: 600;
                letter-spacing: 0.01em;
            }}

            [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
            [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
                color: rgba(255, 255, 255, 0.72) !important;
            }}

            [data-testid="stSidebar"] div[data-baseweb="select"] > div,
            [data-testid="stSidebar"] div[data-baseweb="input"] > div,
            [data-testid="stSidebar"] .stDateInput > div > div {{
                background: rgba(7, 18, 30, 0.55);
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 16px;
            }}

            [data-testid="stSidebar"] svg {{
                fill: #f3f7fb;
                color: #f3f7fb;
            }}

            [data-testid="stSidebar"] [data-baseweb="tag"] {{
                background: rgba(200, 135, 25, 0.2);
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-radius: 999px;
            }}

            [data-testid="stSidebar"] .stMultiSelect span,
            [data-testid="stSidebar"] .stDateInput input,
            [data-testid="stSidebar"] input,
            [data-testid="stSidebar"] [data-baseweb="select"] input {{
                color: #f3f7fb !important;
            }}

            div[data-testid="metric-container"] {{
                background: linear-gradient(180deg, {THEME["surface"]} 0%, {THEME["surface_alt"]} 100%);
                border: 1px solid {THEME["border"]};
                border-radius: 22px;
                padding: 1rem 1rem 0.95rem 1rem;
                min-height: 118px;
                box-shadow: 0 14px 32px rgba(15, 23, 42, 0.06);
            }}

            div[data-testid="metric-container"] label[data-testid="stMetricLabel"] p {{
                color: {THEME["muted"]} !important;
                font-size: 0.76rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.08em;
            }}

            div[data-testid="metric-container"] [data-testid="stMetricValue"] {{
                color: {THEME["text"]} !important;
                font-size: 2rem;
                font-weight: 700;
                line-height: 1.1;
            }}

            div[data-testid="metric-container"] [data-testid="stMetricDelta"] {{
                color: {THEME["success"]} !important;
                font-weight: 600;
            }}

            div[data-testid="stPlotlyChart"],
            div[data-testid="stDataFrame"],
            div[data-testid="stAlert"] {{
                background: {THEME["surface"]};
                border: 1px solid {THEME["border"]};
                border-radius: 24px;
                padding: 0.8rem 0.9rem 0.45rem 0.9rem;
                box-shadow: 0 14px 32px rgba(15, 23, 42, 0.05);
            }}

            div[data-testid="stAlert"] {{
                padding: 0.85rem 1rem;
            }}

            div[data-testid="stAlert"] p {{
                margin-bottom: 0;
            }}

            button[data-baseweb="tab"] {{
                border-radius: 999px;
                height: 2.55rem;
                padding: 0 1rem;
                background: rgba(25, 53, 82, 0.04);
            }}

            button[data-baseweb="tab"] p {{
                color: {THEME["muted"]};
                font-weight: 600;
            }}

            button[data-baseweb="tab"][aria-selected="true"] {{
                background: {THEME["primary"]};
                border-color: {THEME["primary"]};
            }}

            button[data-baseweb="tab"][aria-selected="true"] p {{
                color: #ffffff !important;
            }}

            .hero-shell {{
                background: linear-gradient(135deg, #0f2942 0%, #1d476f 70%, #2b5f8d 100%);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 28px;
                padding: 1.7rem 1.9rem;
                box-shadow: 0 18px 40px rgba(11, 21, 34, 0.18);
                margin-bottom: 1rem;
            }}

            .hero-kicker {{
                color: rgba(255, 255, 255, 0.72);
                font-size: 0.77rem;
                font-weight: 700;
                letter-spacing: 0.14em;
                text-transform: uppercase;
                margin-bottom: 0.55rem;
            }}

            .hero-title {{
                color: #ffffff !important;
                font-size: 2.15rem;
                font-weight: 760;
                line-height: 1.08;
                margin-bottom: 0.45rem;
            }}

            .hero-subtitle {{
                color: rgba(255, 255, 255, 0.92) !important;
                font-size: 1.03rem;
                max-width: 72ch;
                margin-bottom: 0.55rem;
            }}

            .hero-caption {{
                color: rgba(255, 255, 255, 0.72) !important;
                font-size: 0.94rem;
                max-width: 76ch;
            }}

            .status-grid {{
                display: grid;
                grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 0.8rem;
                margin-bottom: 1.2rem;
            }}

            .status-card {{
                background: {THEME["surface"]};
                border: 1px solid {THEME["border"]};
                border-radius: 18px;
                padding: 0.85rem 1rem;
                box-shadow: 0 10px 24px rgba(15, 23, 42, 0.04);
            }}

            .status-label {{
                color: {THEME["muted"]};
                font-size: 0.72rem;
                font-weight: 700;
                letter-spacing: 0.1em;
                text-transform: uppercase;
                margin-bottom: 0.22rem;
            }}

            .status-value {{
                color: {THEME["text"]};
                font-size: 1rem;
                font-weight: 650;
            }}

            .callout-card {{
                background: linear-gradient(180deg, {THEME["surface"]} 0%, {THEME["surface_alt"]} 100%);
                border: 1px solid {THEME["border"]};
                border-left: 5px solid {THEME["accent"]};
                border-radius: 22px;
                padding: 1rem 1.1rem;
                margin-bottom: 1rem;
                box-shadow: 0 10px 24px rgba(15, 23, 42, 0.04);
            }}

            .callout-title {{
                color: {THEME["text"]};
                font-size: 0.82rem;
                font-weight: 700;
                letter-spacing: 0.1em;
                text-transform: uppercase;
                margin-bottom: 0.35rem;
            }}

            .callout-body {{
                color: {THEME["text"]};
                font-size: 0.96rem;
                line-height: 1.5;
            }}

            .sidebar-note {{
                color: rgba(255, 255, 255, 0.68);
                font-size: 0.78rem;
                line-height: 1.45;
                margin-bottom: 1rem;
            }}

            @media (max-width: 980px) {{
                .block-container {{
                    padding-left: 1rem;
                    padding-right: 1rem;
                }}

                .hero-title {{
                    font-size: 1.7rem;
                }}

                .status-grid {{
                    grid-template-columns: 1fr;
                }}
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str | None = None) -> None:
    effective_subtitle = subtitle or APP_SUBTITLE
    st.markdown(
        f"""
        <section class="hero-shell">
            <div class="hero-kicker">Operaciones | Produccion | Completacion</div>
            <div class="hero-title">{html.escape(title)}</div>
            <div class="hero-subtitle">{html.escape(effective_subtitle)}</div>
            <div class="hero-caption">{html.escape(APP_DESCRIPTION)}</div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def _render_sidebar_filters(dataframe: pd.DataFrame) -> dict[str, Any]:
    st.sidebar.markdown("<div class='sidebar-note'>Seleccion vacia = todos los valores disponibles.</div>", unsafe_allow_html=True)
    st.sidebar.header("Filtros")
    st.sidebar.caption(APP_SUBTITLE)

    filters: dict[str, Any] = {}
    for column in FILTER_COLUMNS:
        if column not in dataframe.columns:
            continue
        options = get_filter_values(dataframe, column)
        filters[column] = st.sidebar.multiselect(
            DISPLAY_NAMES.get(column, column),
            options,
            placeholder="Todos",
        )

    min_date, max_date = get_date_bounds(dataframe)
    selected_dates = st.sidebar.date_input(
        "Rango de fechas",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    if isinstance(selected_dates, (list, tuple)) and len(selected_dates) == 2:
        filters["start_date"], filters["end_date"] = selected_dates
    else:
        filters["start_date"] = min_date
        filters["end_date"] = max_date

    st.sidebar.caption(
        "Fuente prioritaria: dataset procesado o URL configurada. "
        "Fallback automatico: CSV de ejemplo en data/raw."
    )
    return filters


def load_dashboard_context() -> DashboardContext:
    try:
        raw_df, metadata = load_operational_dataset()
    except DataLoaderError as error:
        st.error(f"No fue posible cargar el dataset operativo: {error}")
        st.stop()

    filters = _render_sidebar_filters(raw_df)
    filtered_df = filter_operational_dataset(raw_df, filters)

    if filtered_df.empty:
        st.warning("Los filtros aplicados no devuelven registros. Ajusta los criterios del sidebar.")
        st.stop()

    return DashboardContext(
        raw_df=raw_df,
        filtered_df=filtered_df,
        metadata=metadata,
        filters=filters,
    )


def render_source_status(context: DashboardContext) -> None:
    source_name = html.escape(str(context.metadata["source_name"]))
    date_range = html.escape(format_date_range(context.filtered_df))
    record_count = f"{len(context.filtered_df)} / {len(context.raw_df)}"

    st.markdown(
        f"""
        <section class="status-grid">
            <div class="status-card">
                <div class="status-label">Fuente activa</div>
                <div class="status-value">{source_name}</div>
            </div>
            <div class="status-card">
                <div class="status-label">Rango temporal</div>
                <div class="status-value">{date_range}</div>
            </div>
            <div class="status-card">
                <div class="status-label">Registros filtrados</div>
                <div class="status-value">{record_count}</div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_metric_cards(metrics: list[dict[str, Any]]) -> None:
    if not metrics:
        return

    cards_per_row = 4 if len(metrics) <= 4 else 3
    for start in range(0, len(metrics), cards_per_row):
        row_metrics = metrics[start : start + cards_per_row]
        columns = st.columns(len(row_metrics))
        for column, metric in zip(columns, row_metrics):
            column.metric(metric["label"], metric["value"], metric.get("delta"))


def render_dataframe_preview(dataframe: pd.DataFrame, max_rows: int = 10) -> None:
    preview_columns = [
        column
        for column in [
            "fecha",
            "empresa",
            "cuenca",
            "areayacimiento",
            "provincia",
            "tipo_de_recurso",
            "prod_pet",
            "prod_gas",
            "cantidad_fracturas",
            "longitud_rama_horizontal_m",
        ]
        if column in dataframe.columns
    ]
    st.dataframe(rename_for_display(dataframe[preview_columns].head(max_rows)), use_container_width=True, hide_index=True)


def render_home_callout() -> None:
    st.markdown(
        """
        <section class="callout-card">
            <div class="callout-title">Lectura recomendada</div>
            <div class="callout-body">
                Usa el menu lateral para navegar entre resumen, produccion, completacion y comparacion.
                La seleccion vacia en filtros equivale a ver todo el universo disponible.
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
