from __future__ import annotations

import streamlit as st

from src.charts import create_operator_bar_chart, create_time_series_chart
from src.config import APP_SUBTITLE, APP_TITLE, VISUALIZATION_REQUIREMENTS
from src.metrics import build_monthly_summary, build_operator_summary, compute_executive_kpis
from src.ui import (
    configure_page,
    load_dashboard_context,
    render_dataframe_preview,
    render_home_callout,
    render_metric_cards,
    render_page_header,
    render_source_status,
)
from src.utils import format_compact_number, show_visualization_warnings


def main() -> None:
    configure_page("Inicio")
    render_page_header(APP_TITLE, APP_SUBTITLE)

    context = load_dashboard_context()
    render_source_status(context)
    render_home_callout()

    kpis = compute_executive_kpis(context.filtered_df)
    render_metric_cards(
        [
            {"label": "Operadores activos", "value": f"{kpis['operadores_activos']}"},
            {"label": "Areas activas", "value": f"{kpis['areas_activas']}"},
            {"label": "Petroleo acumulado", "value": format_compact_number(kpis["petroleo_acumulado"], " bbl")},
            {"label": "Gas acumulado", "value": format_compact_number(kpis["gas_acumulado"], " m3")},
        ]
    )

    st.subheader("Contexto del proyecto")
    st.write(
        "Esta aplicacion esta preparada para mostrar desempeno operativo de pozos no convencionales "
        "con foco en produccion, completacion y comparacion entre operadores. "
        "La capa de ingestion admite URLs, archivos locales y fallback a datos mock."
    )

    monthly_summary = build_monthly_summary(context.filtered_df)
    operator_summary = build_operator_summary(context.filtered_df)

    chart_left, chart_right = st.columns(2)
    with chart_left:
        show_visualization_warnings(
            monthly_summary,
            VISUALIZATION_REQUIREMENTS["serie_petroleo"],
            "Serie temporal de petroleo",
        )
        oil_chart = create_time_series_chart(
            monthly_summary,
            metric="prod_pet",
            title="Tendencia mensual de petroleo",
            color="#1f3a5f",
        )
        if oil_chart is not None:
            st.plotly_chart(oil_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para la tendencia de petroleo.")

    with chart_right:
        show_visualization_warnings(
            operator_summary,
            VISUALIZATION_REQUIREMENTS["petroleo_por_operador"],
            "Produccion por operador",
        )
        operator_chart = create_operator_bar_chart(
            operator_summary,
            metric="prod_pet",
            title="Top operadores por petroleo acumulado",
        )
        if operator_chart is not None:
            st.plotly_chart(operator_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para comparar operadores.")

    st.subheader("Vista previa del dataset")
    st.write("Esta tabla permite validar rapidamente el esquema operativo y los campos listos para analisis.")
    render_dataframe_preview(context.filtered_df, max_rows=12)


if __name__ == "__main__":
    main()
