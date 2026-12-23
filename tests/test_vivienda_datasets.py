from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]

SERPAVI_MART = (
    ROOT
    / "artifacts"
    / "mart"
    / "serpavi-alquiler"
    / "2024"
    / "mart_serpavi_alquiler_secciones.parquet"
)
RENTA_MART = (
    ROOT
    / "artifacts"
    / "mart"
    / "renta-media-secciones"
    / "2023"
    / "mart_renta_media_secciones.parquet"
)
COMPRA_MART = (
    ROOT
    / "artifacts"
    / "mart"
    / "registradores-compraventas"
    / "2026"
    / "mart_compraventas_residencial.parquet"
)
VV_CLEAN = (
    ROOT
    / "artifacts"
    / "clean"
    / "registro-viviendas-vacacionales"
    / "2026"
    / "viviendas_vacacionales_registro_2026_clean.parquet"
)
VV_POSTAL = (
    ROOT
    / "artifacts"
    / "mart"
    / "registro-viviendas-vacacionales"
    / "2026"
    / "mart_viviendas_vacacionales_postal.parquet"
)
VV_RESUMEN = (
    ROOT
    / "artifacts"
    / "mart"
    / "registro-viviendas-vacacionales"
    / "2026"
    / "mart_viviendas_vacacionales_resumen.parquet"
)
VV_GEOCOD = ROOT / "parquet" / "vivienda" / "viviendas_vacacionales_geocodificadas.parquet"
HIERARCHY = ROOT / "parquet" / "geografia" / "dim_hierarchy.parquet"


def _row(sql: str) -> tuple:
    con = duckdb.connect()
    try:
        return con.execute(sql).fetchone()
    finally:
        con.close()


def test_serpavi_2023_matches_official_total() -> None:
    total, sections, year_min, year_max, con_canon = _row(
        f"""
        SELECT
            sum(n_testigos) FILTER (WHERE year = 2023 AND tipo_vivienda = 'VC'),
            count(DISTINCT seccion_code),
            min(year),
            max(year),
            count(*) FILTER (
                WHERE year = 2023 AND tipo_vivienda = 'VC' AND alquiler_m2_med IS NOT NULL
            )
        FROM read_parquet('{SERPAVI_MART.as_posix()}')
        """
    )
    # Informe SERPAVI 2025: 20.438 testigos en el municipio de Las Palmas de GC.
    assert total == 20438
    assert sections >= 270
    assert (year_min, year_max) == (2011, 2024)
    assert con_canon >= 240


def test_serpavi_crosswalk_with_geography() -> None:
    joined = _row(
        f"""
        SELECT count(DISTINCT s.seccion_code)
        FROM read_parquet('{SERPAVI_MART.as_posix()}') AS s
        JOIN read_parquet('{HIERARCHY.as_posix()}') AS h USING (seccion_code)
        """
    )[0]
    assert joined >= 270


def test_renta_media_sections_join_serpavi() -> None:
    rows, bad, joined = _row(
        f"""
        WITH renta AS (SELECT * FROM read_parquet('{RENTA_MART.as_posix()}')),
             alquiler AS (
                 SELECT DISTINCT seccion_code
                 FROM read_parquet('{SERPAVI_MART.as_posix()}')
                 WHERE year = 2023
             )
        SELECT
            (SELECT count(*) FROM renta),
            (SELECT count(*) FROM renta WHERE renta_neta_media_hogar IS NULL OR renta_neta_media_hogar <= 0),
            (SELECT count(*) FROM renta JOIN alquiler USING (seccion_code))
        """
    )
    assert rows >= 270
    assert bad == 0
    assert joined >= 240


def test_registradores_has_three_ambitos_and_latest_las_palmas() -> None:
    ambitos, min_year, max_year, price = _row(
        f"""
        SELECT
            list(DISTINCT ambito ORDER BY ambito),
            min(year),
            max(year),
            max(viviendas_precio_m2) FILTER (
                WHERE ambito = 'provincia' AND year = (SELECT max(year) FROM read_parquet('{COMPRA_MART.as_posix()}'))
                  AND quarter = (SELECT max(quarter) FROM read_parquet('{COMPRA_MART.as_posix()}') WHERE year = (SELECT max(year) FROM read_parquet('{COMPRA_MART.as_posix()}')))
            )
        FROM read_parquet('{COMPRA_MART.as_posix()}')
        """
    )
    assert ambitos == ["comunidad", "nacional", "provincia"]
    assert min_year == 2007
    assert max_year >= 2026
    assert price is not None and price > 0


def test_registro_vv_summary_matches_clean_and_postal() -> None:
    clean_rows, postal_rows, postal_vv, postal_plazas, resumen = _row(
        f"""
        SELECT
            (SELECT count(*) FROM read_parquet('{VV_CLEAN.as_posix()}')),
            (SELECT count(*) FROM read_parquet('{VV_POSTAL.as_posix()}')),
            (SELECT sum(viviendas) FROM read_parquet('{VV_POSTAL.as_posix()}')),
            (SELECT sum(plazas) FROM read_parquet('{VV_POSTAL.as_posix()}')),
            (SELECT (viviendas, plazas, con_coordenadas, pct_con_coordenadas)
             FROM read_parquet('{VV_RESUMEN.as_posix()}'))
        """
    )
    viviendas, plazas, con_coordenadas, pct = resumen
    assert clean_rows > 0
    assert postal_rows > 0
    assert viviendas == clean_rows == postal_vv
    assert plazas == postal_plazas
    assert 0 <= con_coordenadas <= viviendas
    assert 0 <= pct <= 100


def test_registro_vv_geocoding_flags() -> None:
    sin_coord, fuera_gc = _row(
        f"""
        SELECT
            count(*) FILTER (WHERE NOT tiene_coordenadas),
            count(*) FILTER (WHERE NOT coord_en_gran_canaria)
        FROM read_parquet('{VV_CLEAN.as_posix()}')
        """
    )
    # Hay una cuota relevante de registros sin coordenadas utiles: el flag debe detectarla.
    assert sin_coord > 0
    assert fuera_gc >= sin_coord


def test_geocoded_vv_artifact_integrity() -> None:
    rows, clean_rows, con_coords, geocod, bad_precision = _row(
        f"""
        SELECT
            (SELECT count(*) FROM read_parquet('{VV_GEOCOD.as_posix()}')),
            (SELECT count(*) FROM read_parquet('{VV_CLEAN.as_posix()}')),
            (SELECT count(*) FROM read_parquet('{VV_GEOCOD.as_posix()}') WHERE latitud_final IS NOT NULL),
            (SELECT count(*) FROM read_parquet('{VV_GEOCOD.as_posix()}') WHERE origen_coordenada = 'geocodificada'),
            (SELECT count(*) FROM read_parquet('{VV_GEOCOD.as_posix()}') WHERE precision_geocod IS NULL)
        """
    )
    assert rows == clean_rows
    assert con_coords > 3106
    assert geocod > 0
    assert bad_precision == 0
