from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))

from utils import queries, sources

DATAFRAME_QUERIES = [
    "poblacion_trend",
    "paro_trend_total",
    "paro_por_distrito",
    "evolucion_estructura_edad",
    "envejecimiento_distritos",
    "secciones_censales_map",
    "paro_mensual_sexo",
    "paro_por_edad_anios",
    "paro_juvenil_barrios",
    "barrios_paro_top10",
    "renta_por_distrito",
    "empresas_evolucion",
    "autonomos_trend",
    "demanda_coworking",
    "autonomos_sectores",
    "ocupacion_hotelera",
    "pernottamenti_mensili",
    "spesa_per_paese",
    "vivienda_vacacional_trend",
    "vivienda_vacacional_estacionalidad",
    "accidentes_evolucion",
    "accidentes_franja_horaria",
    "gtfs_paradas_map",
    "sitycleta_stations",
    "calidad_aire_estaciones",
    "calidad_aire_stazioni_geo",
    "calidad_aire_gemelo",
    "distritos_resumen",
    "callejero_stats",
]


def test_sources_resolve_manifest_artifacts() -> None:
    path = sources.artifact_path(
        "poblacion-serie-historica", "mart", "mart_poblacion_trend.parquet"
    )
    assert path.exists()
    assert sources.latest_period("paro-sexo-edad") == "2026-M11"
    assert 2026 in sources.partial_years("paro-sexo-edad")


def test_dashboard_queries_use_migrated_artifacts() -> None:
    assert queries.kpi_poblacion() == 384340
    assert queries.kpi_paro() == 28502
    assert queries.kpi_empresas() == 11296
    assert queries.kpi_ocupacion_hotelera() == 79.0
    assert queries.paro_mensual_sexo()["periodo"].max() == "2026-M11"
    assert set(queries.accidentes_evolucion()["year"]) == set(range(1998, 2017))
    assert queries.autonomos_trend().set_index("year").loc[2025, "autonomos"] == 24268
    assert queries.autonomos_trend().set_index("year").loc[2026, "autonomos"] == 21170
    assert queries.ocupacion_hotelera()["anno"].max() == 2026
    assert queries.vivienda_vacacional_trend()["periodo"].iloc[-1] == "2026-M10"


def test_autonomos_sectores_uses_latest_mart_year() -> None:
    df = queries.autonomos_sectores()
    top = df.iloc[0]
    assert "Comercio" in top["sector"]
    assert top["media"] == 4800


def test_renta_uses_migrated_sections_and_legacy_geo() -> None:
    df = queries.renta_por_distrito()
    assert len(df) == 5
    assert {"distrito", "sueldos", "pensiones", "desempleo", "otros"} <= set(df.columns)
    distritos = df.set_index("distrito")
    assert distritos.loc["Distrito 05 - Las Palmas de Gran Canaria", "sueldos"] == pytest.approx(
        65.7
    )


def test_legacy_fallback_is_explicit_and_works() -> None:
    df = queries.paro_por_distrito()
    assert not df.empty
    assert {"distrito", "tasa_paro"} <= set(df.columns)
    assert not queries.gtfs_paradas_map().empty
    assert len(queries.calidad_aire_gemelo()) == 4


@pytest.mark.parametrize("function_name", DATAFRAME_QUERIES)
def test_dashboard_dataframe_queries(function_name: str) -> None:
    df = getattr(queries, function_name)()
    assert not df.empty, f"{function_name} ha restituito un DataFrame vuoto"
