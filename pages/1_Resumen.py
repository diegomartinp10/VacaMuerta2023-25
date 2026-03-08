from __future__ import annotations

import streamlit as st

from src.charts import create_area_bar_chart, create_operator_bar_chart, create_time_series_chart
from src.config import VISUALIZATION_REQUIREMENTS
from src.insights import generate_operational_insights
from src.metrics import build_area_summary, build_monthly_summary, build_operator_summary, compute_executive_kpis
from src.ui import configure_page, load_dashboard_context, render_metric_cards, render_page_header, render_source_status
from src.utils import format_compact_number, format_percent, show_visualization_warnings


def main() -> None:
    configure_page("Resumen Ejecutivo")
    render_page_header("Resumen Ejecutivo", "KPIs operativos y lectura rapida del desempeno del portfolio filtrado.")

    context = load_dashboard_context()
    render_source_status(context)

    kpis = compute_executive_kpis(context.filtered_df)
    render_metric_cards(
        [
            {"label": "Petroleo acumulado", "value": format_compact_number(kpis["petroleo_acumulado"], " bbl")},
            {"label": "Gas acumulado", "value": format_compact_number(kpis["gas_acumulado"], " m3")},
            {"label": "Promedio mensual", "value": format_compact_number(kpis["promedio_mensual_petroleo"], " bbl")},
            {
                "label": "Variacion mensual",
                "value": format_percent(kpis["variacion_mensual_petroleo_pct"]),
            },
            {"label": "Fracturas totales", "value": format_compact_number(kpis["fracturas_totales"])},
            {"label": "Operador lider", "value": kpis["operador_lider"] or "n/d"},
        ]
    )

    monthly_summary = build_monthly_summary(context.filtered_df)
    operator_summary = build_operator_summary(context.filtered_df)
    area_summary = build_area_summary(context.filtered_df)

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
            title="Tendencia mensual de produccion de petroleo",
            color="#1f3a5f",
        )
        if oil_chart is not None:
            st.plotly_chart(oil_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para la serie temporal de petroleo.")

    with chart_right:
        show_visualization_warnings(
            operator_summary,
            VISUALIZATION_REQUIREMENTS["petroleo_por_operador"],
            "Petroleo por operador",
        )
        operator_chart = create_operator_bar_chart(
            operator_summary,
            metric="prod_pet",
            title="Ranking de operadores por petroleo acumulado",
        )
        if operator_chart is not None:
            st.plotly_chart(operator_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para el ranking de operadores.")

    show_visualization_warnings(
        area_summary,
        VISUALIZATION_REQUIREMENTS["petroleo_por_area"],
        "Petroleo por area",
    )
    area_chart = create_area_bar_chart(
        area_summary.head(10),
        metric="prod_pet",
        title="Top areas / yacimientos por petroleo acumulado",
    )
    if area_chart is not None:
        st.plotly_chart(area_chart, use_container_width=True)
    else:
        st.info("No hay datos suficientes para comparar areas.")

    st.subheader("Hallazgos automaticos")
    insights = generate_operational_insights(context.filtered_df)
    if insights:
        for insight in insights:
            st.write(f"- {insight}")
    else:
        st.info("Todavia no hay datos suficientes para generar hallazgos.")


if __name__ == "__main__":
    main()
