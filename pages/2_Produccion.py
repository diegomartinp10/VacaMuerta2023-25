from __future__ import annotations

import streamlit as st

from src.charts import create_area_bar_chart, create_operator_bar_chart, create_time_series_chart
from src.config import VISUALIZATION_REQUIREMENTS
from src.metrics import build_area_summary, build_monthly_summary, build_operator_summary
from src.ui import configure_page, load_dashboard_context, render_page_header, render_source_status
from src.utils import rename_for_display, show_visualization_warnings


def main() -> None:
    configure_page("Produccion")
    render_page_header("Produccion", "Analisis de petroleo y gas con series temporales y aperturas por operador y area.")

    context = load_dashboard_context()
    render_source_status(context)

    monthly_summary = build_monthly_summary(context.filtered_df)
    operator_summary = build_operator_summary(context.filtered_df)
    area_summary = build_area_summary(context.filtered_df)

    oil_tab, gas_tab = st.tabs(["Petroleo", "Gas"])

    with oil_tab:
        st.write("La vista prioriza produccion acumulada y tendencia mensual de petroleo para el universo filtrado.")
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
                title="Serie temporal de petroleo",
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
                title="Petroleo acumulado por operador",
            )
            if operator_chart is not None:
                st.plotly_chart(operator_chart, use_container_width=True)
            else:
                st.info("No hay datos suficientes para el ranking de petroleo por operador.")

        show_visualization_warnings(
            area_summary,
            VISUALIZATION_REQUIREMENTS["petroleo_por_area"],
            "Petroleo por area",
        )
        area_chart = create_area_bar_chart(
            area_summary.head(10),
            metric="prod_pet",
            title="Petroleo acumulado por area / yacimiento",
        )
        if area_chart is not None:
            st.plotly_chart(area_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para el ranking de petroleo por area.")

    with gas_tab:
        st.write("La vista de gas permite comparar el perfil temporal y la concentracion por operador y area.")
        chart_left, chart_right = st.columns(2)

        with chart_left:
            show_visualization_warnings(
                monthly_summary,
                VISUALIZATION_REQUIREMENTS["serie_gas"],
                "Serie temporal de gas",
            )
            gas_chart = create_time_series_chart(
                monthly_summary,
                metric="prod_gas",
                title="Serie temporal de gas",
                color="#d9910b",
            )
            if gas_chart is not None:
                st.plotly_chart(gas_chart, use_container_width=True)
            else:
                st.info("No hay datos suficientes para la serie temporal de gas.")

        with chart_right:
            show_visualization_warnings(
                operator_summary,
                VISUALIZATION_REQUIREMENTS["gas_por_operador"],
                "Gas por operador",
            )
            operator_chart = create_operator_bar_chart(
                operator_summary,
                metric="prod_gas",
                title="Gas acumulado por operador",
            )
            if operator_chart is not None:
                st.plotly_chart(operator_chart, use_container_width=True)
            else:
                st.info("No hay datos suficientes para el ranking de gas por operador.")

        show_visualization_warnings(
            area_summary,
            VISUALIZATION_REQUIREMENTS["gas_por_area"],
            "Gas por area",
        )
        area_chart = create_area_bar_chart(
            area_summary.head(10),
            metric="prod_gas",
            title="Gas acumulado por area / yacimiento",
        )
        if area_chart is not None:
            st.plotly_chart(area_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para el ranking de gas por area.")

    st.subheader("Tabla mensual")
    st.dataframe(rename_for_display(monthly_summary), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
