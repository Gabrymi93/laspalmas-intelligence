from __future__ import annotations

import sys
from pathlib import Path

import duckdb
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
    "serpavi_alquiler_evolucion",
    "serpavi_alquiler_por_distrito",
    "esfuerzo_alquiler_secciones",
    "compraventas_precio_evolucion",
    "viviendas_vacacionales_postal",
    "viviendas_vacacionales_resumen",
    "presion_habitacional_secciones",
    "viviendas_vacacionales_por_barrio",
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


def _artifact(slug: str, layer: str, filename: str) -> str:
    return sources.artifact_path(slug, layer, filename).as_posix()


def _row(sql: str):
    con = duckdb.connect()
    try:
        return con.execute(sql).fetchone()
    finally:
        con.close()


def _rows(sql: str) -> list:
    con = duckdb.connect()
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def _scalar(sql: str):
    return _row(sql)[0]


def test_sources_resolve_manifest_artifacts() -> None:
    path = sources.artifact_path(
        "poblacion-serie-historica", "mart", "mart_poblacion_trend.parquet"
    )
    assert path.exists()
    latest_paro = _scalar(
        f"SELECT max(periodo_code) FROM read_parquet("
        f"'{_artifact('paro-sexo-edad', 'mart', 'mart_paro_trend.parquet')}')"
    )
    assert sources.latest_period("paro-sexo-edad") == latest_paro
    assert 2026 in sources.partial_years("paro-sexo-edad")


def test_dashboard_queries_use_migrated_artifacts() -> None:
    poblacion = _artifact("poblacion-serie-historica", "mart", "mart_poblacion_trend.parquet")
    paro = _artifact("paro-sexo-edad", "mart", "mart_paro_trend.parquet")
    empresas = _artifact("empresas-estrato", "mart", "mart_empresas_total.parquet")
    hotel = _artifact("turismo-ocupacion-hotel", "mart", "mart_ocupacion_hotel.parquet")
    vivienda = _artifact(
        "turismo-vivienda-vacacional", "mart", "mart_vivienda_vacacional_mensile.parquet"
    )

    assert queries.kpi_poblacion() == int(
        _scalar(
            f"SELECT poblacion FROM read_parquet('{poblacion}') "
            "WHERE poblacion IS NOT NULL ORDER BY year DESC LIMIT 1"
        )
    )
    assert queries.kpi_paro() == int(
        _scalar(
            f"SELECT round(avg(total)) FROM read_parquet('{paro}') "
            f"WHERE year=(SELECT max(year) FROM read_parquet('{paro}'))"
        )
    )
    assert queries.kpi_empresas() == int(
        _scalar(
            f"SELECT round(total_empresas) FROM read_parquet('{empresas}') "
            "ORDER BY year DESC LIMIT 1"
        )
    )
    assert queries.kpi_ocupacion_hotelera() == float(
        _scalar(
            f"SELECT round(ocupacion_pct, 1) FROM read_parquet('{hotel}') "
            "WHERE categoria_code='_T' ORDER BY year DESC LIMIT 1"
        )
    )

    assert queries.paro_mensual_sexo()["periodo"].max() == sources.latest_period("paro-sexo-edad")
    assert set(queries.accidentes_evolucion()["year"]) == set(
        _scalar(
            "SELECT list(year ORDER BY year) FROM read_parquet('"
            f"{_artifact('atestados-accidentes', 'mart', 'mart_atestados_anual.parquet')}')"
        )
    )
    expected_autonomos = {
        int(year): round(value)
        for year, value in _rows(
            "SELECT year, autonomos FROM read_parquet("
            f"'{_artifact('autonomos', 'mart', 'mart_autonomos_trend.parquet')}')"
        )
    }
    actual_autonomos = dict(
        zip(
            queries.autonomos_trend()["year"].astype(int),
            queries.autonomos_trend()["autonomos"].round().astype(float).astype(int),
        )
    )
    assert actual_autonomos == expected_autonomos

    latest_vivienda = _scalar(
        f"SELECT printf('%04d-M%02d', year, month) FROM read_parquet('{vivienda}') "
        "ORDER BY year DESC, month DESC LIMIT 1"
    )
    assert queries.vivienda_vacacional_trend()["periodo"].iloc[-1] == latest_vivienda


def test_vivienda_queries_use_new_artifacts() -> None:
    evol = queries.serpavi_alquiler_evolucion()
    assert int(evol["year"].max()) == int(sources.latest_period("serpavi-alquiler"))
    assert evol["mediana_secciones"].notna().all()

    distritos = queries.serpavi_alquiler_por_distrito()
    assert len(distritos) == 5
    assert {"distrito", "alquiler_m2_med_pond", "testigos"} <= set(distritos.columns)

    esfuerzo = queries.esfuerzo_alquiler_secciones()
    assert not esfuerzo.empty
    assert {"seccion_code", "distrito", "alquiler_mes_med", "renta_neta_media_hogar", "esfuerzo_pct"} <= set(esfuerzo.columns)

    compra = queries.compraventas_precio_evolucion()
    assert compra["periodo"].max() == sources.latest_period("registradores-compraventas")
    assert {"las_palmas", "canarias", "espana"} <= set(compra.columns)

    resumen = queries.viviendas_vacacionales_resumen()
    postal = queries.viviendas_vacacionales_postal()
    assert int(resumen["viviendas"].iloc[0]) == int(postal["viviendas"].sum())

    presion = queries.presion_habitacional_secciones()
    assert len(presion) == 275
    assert {"vv_georreferenciadas", "vv_georreferenciadas_por_1000_hab", "esfuerzo_pct", "indice_presion", "geojson"} <= set(presion.columns)
    assert presion["indice_presion"].notna().sum() >= 200
    vv_asignadas = int(presion["vv_georreferenciadas"].sum())
    assert 0 < vv_asignadas <= int(resumen["viviendas"].iloc[0])

    barrios = queries.viviendas_vacacionales_por_barrio()
    assert not barrios.empty
    assert int(barrios["vv_georreferenciadas"].sum()) == vv_asignadas


def test_autonomos_sectores_uses_latest_mart_year() -> None:
    mart = _artifact("autonomos-sectores", "mart", "mart_autonomos_sectores.parquet")
    expected_sector, expected_media = _row(
        f"SELECT sector, round(media_anual) FROM read_parquet('{mart}') "
        "WHERE year=(SELECT max(year) FROM read_parquet("
        f"'{mart}')) ORDER BY media_anual DESC LIMIT 1"
    )
    df = queries.autonomos_sectores()
    top = df.iloc[0]
    assert top["sector"] == expected_sector
    assert top["media"] == expected_media


def test_renta_uses_migrated_sections_and_legacy_geo() -> None:
    df = queries.renta_por_distrito()
    assert len(df) == 5
    assert {"distrito", "sueldos", "pensiones", "desempleo", "otros"} <= set(df.columns)
    sueldos = df.set_index("distrito")["sueldos"]
    assert sueldos.notna().all()


def test_legacy_fallback_is_explicit_and_works() -> None:
    df = queries.paro_por_distrito()
    assert not df.empty
    assert {"distrito", "tasa_paro"} <= set(df.columns)
    assert not queries.gtfs_paradas_map().empty
    assert len(queries.calidad_aire_gemelo()) == 4


def test_presion_sql_matches_dashboard_queries(monkeypatch) -> None:
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    con.execute("SET geometry_always_xy = true;")
    monkeypatch.chdir(ROOT)
    try:
        sql_sec = con.execute(
            (ROOT / "sql" / "052_presion_habitacional_secciones.sql").read_text()
        ).fetchdf()
        dash_sec = queries.presion_habitacional_secciones().head(25)
        assert sql_sec["seccion_code"].tolist() == dash_sec["seccion_code"].tolist()
        for col in ["vv_georreferenciadas", "esfuerzo_pct", "indice_presion"]:
            assert sql_sec[col].tolist() == dash_sec[col].tolist()

        sql_bar = con.execute(
            (ROOT / "sql" / "053_viviendas_vacacionales_por_barrio.sql").read_text()
        ).fetchdf()
        dash_bar = queries.viviendas_vacacionales_por_barrio().head(15)
        assert sql_bar["barrio"].tolist() == dash_bar["barrio"].tolist()
        assert sql_bar["vv_georreferenciadas"].tolist() == dash_bar["vv_georreferenciadas"].tolist()
    finally:
        con.close()


@pytest.mark.parametrize("function_name", DATAFRAME_QUERIES)
def test_dashboard_dataframe_queries(function_name: str) -> None:
    df = getattr(queries, function_name)()
    assert not df.empty, f"{function_name} ha restituito un DataFrame vuoto"
