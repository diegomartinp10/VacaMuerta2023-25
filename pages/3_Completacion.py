from __future__ import annotations

import streamlit as st

from src.charts import create_completion_scatter_chart
from src.config import VISUALIZATION_REQUIREMENTS
from src.metrics import build_completion_summary, build_scatter_dataframe, compute_executive_kpis
from src.ui import configure_page, load_dashboard_context, render_metric_cards, render_page_header, render_source_status
from src.utils import format_compact_number, rename_for_display, show_visualization_warnings


def main() -> None:
    configure_page("Completacion")
    render_page_header("Completacion", "Relacion entre intensidad de fractura, rama horizontal y produccion.")

    context = load_dashboard_context()
    render_source_status(context)

    kpis = compute_executive_kpis(context.filtered_df)
    completion_summary = build_completion_summary(context.filtered_df)
    scatter_fractures = build_scatter_dataframe(context.filtered_df, "cantidad_fracturas")
    scatter_lateral = build_scatter_dataframe(context.filtered_df, "longitud_rama_horizontal_m")

    render_metric_cards(
        [
            {"label": "Fracturas totales", "value": format_compact_number(kpis["fracturas_totales"])},
            {"label": "Rama horizontal total", "value": format_compact_number(kpis["rama_horizontal_total_m"], " m")},
            {"label": "Operadores con completacion", "value": f"{len(completion_summary)}"},
        ]
    )

    st.write(
        "La lectura combina indicadores de completacion con dispersiones de produccion para "
        "identificar si la intensidad operativa luce consistente con el output observado."
    )

    chart_left, chart_right = st.columns(2)

    with chart_left:
        show_visualization_warnings(
            context.filtered_df,
            VISUALIZATION_REQUIREMENTS["fracturas_vs_petroleo"],
            "Fracturas vs petroleo",
        )
        fractures_chart = create_completion_scatter_chart(
            scatter_fractures,
            x_column="cantidad_fracturas",
            title="Fracturas vs produccion de petroleo",
        )
        if fractures_chart is not None:
            st.plotly_chart(fractures_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para analizar fracturas vs produccion.")

    with chart_right:
        show_visualization_warnings(
            context.filtered_df,
            VISUALIZATION_REQUIREMENTS["rama_horizontal_vs_petroleo"],
            "Rama horizontal vs petroleo",
        )
        lateral_chart = create_completion_scatter_chart(
            scatter_lateral,
            x_column="longitud_rama_horizontal_m",
            title="Rama horizontal vs produccion de petroleo",
        )
        if lateral_chart is not None:
            st.plotly_chart(lateral_chart, use_container_width=True)
        else:
            st.info("No hay datos suficientes para analizar rama horizontal vs produccion.")

    st.subheader("Ranking de completacion por operador")
    show_visualization_warnings(
        completion_summary,
        VISUALIZATION_REQUIREMENTS["ranking_completacion"],
        "Ranking de completacion",
    )
    if completion_summary.empty:
        st.info("No hay datos suficientes para construir el ranking de completacion.")
    else:
        st.dataframe(rename_for_display(completion_summary), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
