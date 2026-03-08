from __future__ import annotations

import streamlit as st

from src.charts import create_operator_comparison_chart, create_operator_trend_chart
from src.config import VISUALIZATION_REQUIREMENTS
from src.metrics import build_monthly_operator_summary, build_ranking_table
from src.ui import configure_page, load_dashboard_context, render_page_header, render_source_status
from src.utils import rename_for_display, show_visualization_warnings


def main() -> None:
    configure_page("Comparacion de Operadores")
    render_page_header("Comparacion entre operadores", "Comparacion directa de desempeno y tendencias por operador.")

    context = load_dashboard_context()
    render_source_status(context)

    ranking_table = build_ranking_table(context.filtered_df)
    monthly_operator = build_monthly_operator_summary(context.filtered_df, metric="prod_pet")

    chart_left, chart_right = st.columns(2)

    with chart_left:
        show_visualization_warnings(
            ranking_table,
            VISUALIZATION_REQUIREMENTS["comparacion_operadores"],
            "Comparacion de operadores",
        )
        comparison_chart = create_operator_comparison_chart(ranking_table)
        if comparison_chart is not None:
            st.plotly_chart(comparison_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para comparar operadores.")

    with chart_right:
        show_visualization_warnings(
            monthly_operator,
            VISUALIZATION_REQUIREMENTS["tendencia_operadores"],
            "Tendencia por operador",
        )
        trend_chart = create_operator_trend_chart(
            monthly_operator,
            metric="prod_pet",
            title="Tendencia mensual de petroleo por operador",
        )
        if trend_chart is not None:
            st.plotly_chart(trend_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para la tendencia por operador.")

    st.subheader("Tabla comparativa")
    if ranking_table.empty:
        st.info("No hay datos suficientes para la tabla comparativa.")
    else:
        st.dataframe(rename_for_display(ranking_table), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
