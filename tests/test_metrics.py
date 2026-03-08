from __future__ import annotations

import pandas as pd

from src.metrics import build_monthly_summary, build_operator_summary, compute_executive_kpis


def build_sample_dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "fecha": pd.to_datetime(["2024-01-01", "2024-01-01", "2024-02-01", "2024-02-01"]),
            "empresa": ["Operador A", "Operador B", "Operador A", "Operador B"],
            "cuenca": ["NEUQUINA"] * 4,
            "areayacimiento": ["Area 1", "Area 2", "Area 1", "Area 2"],
            "provincia": ["Neuquen"] * 4,
            "prod_pet": [100.0, 50.0, 120.0, 40.0],
            "prod_gas": [80.0, 20.0, 90.0, 30.0],
            "cantidad_fracturas": [10, 8, 12, 6],
            "longitud_rama_horizontal_m": [1500, 1200, 1600, 1150],
        }
    )


def test_build_monthly_summary_aggregates_by_month() -> None:
    dataframe = build_sample_dataframe()

    summary = build_monthly_summary(dataframe)

    assert summary["prod_pet"].tolist() == [150.0, 160.0]
    assert summary["prod_gas"].tolist() == [100.0, 120.0]


def test_build_operator_summary_sorts_by_oil_descending() -> None:
    dataframe = build_sample_dataframe()

    summary = build_operator_summary(dataframe)

    assert summary["empresa"].tolist() == ["Operador A", "Operador B"]
    assert summary["prod_pet"].tolist() == [220.0, 90.0]


def test_compute_executive_kpis_returns_expected_values() -> None:
    dataframe = build_sample_dataframe()

    kpis = compute_executive_kpis(dataframe)

    assert kpis["petroleo_acumulado"] == 310.0
    assert kpis["gas_acumulado"] == 220.0
    assert round(kpis["promedio_mensual_petroleo"], 2) == 155.0
    assert round(kpis["variacion_mensual_petroleo_pct"], 2) == 6.67
    assert kpis["operador_lider"] == "Operador A"
