from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]

PERNO_LEGACY = ROOT / "parquet" / "turismo" / "pernottamenti_gran_canaria.parquet"
PERNO_NEW = (
    ROOT
    / "artifacts"
    / "mart"
    / "turismo-pernottamenti"
    / "2026"
    / "mart_pernottamenti_mensile.parquet"
)

SPESA_LEGACY = ROOT / "parquet" / "turismo" / "spesa_turistica_paesi.parquet"
SPESA_NEW = (
    ROOT / "artifacts" / "mart" / "turismo-spesa-paesi" / "2017" / "mart_spesa_paesi.parquet"
)

VIVIENDA_LEGACY = ROOT / "parquet" / "turismo" / "vivienda_vacacional_lpgc.parquet"
VIVIENDA_CLEAN = (
    ROOT
    / "artifacts"
    / "clean"
    / "turismo-vivienda-vacacional"
    / "2026"
    / "vivienda_vacacional_2026_clean.parquet"
)
VIVIENDA_MART = (
    ROOT
    / "artifacts"
    / "mart"
    / "turismo-vivienda-vacacional"
    / "2026"
    / "mart_vivienda_vacacional_mensile.parquet"
)


@pytest.mark.skipif(
    not (PERNO_LEGACY.exists() and PERNO_NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_pernottamenti_match_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT anno AS year, mese AS month, OBS_VALUE AS pernottamenti
            FROM read_parquet('{PERNO_LEGACY.as_posix()}')
        ),
        new AS (
            SELECT year, month, pernottamenti
            FROM read_parquet('{PERNO_NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE new.year IS NULL),
            count(*) FILTER (
                WHERE legacy.year IS NOT NULL AND new.year IS NOT NULL
                  AND legacy.pernottamenti IS DISTINCT FROM new.pernottamenti
            )
        FROM legacy FULL JOIN new USING (year, month)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0


@pytest.mark.skipif(
    not (SPESA_LEGACY.exists() and SPESA_NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_spesa_match_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT anno AS year, paese, OBS_VALUE AS spesa
            FROM read_parquet('{SPESA_LEGACY.as_posix()}')
        ),
        new AS (
            SELECT year, paese, spesa
            FROM read_parquet('{SPESA_NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE legacy.year IS NULL),
            count(*) FILTER (WHERE new.year IS NULL),
            -- La fuente 1.3 viene en miles de euros y redondea al millar.
            count(*) FILTER (WHERE abs(legacy.spesa - new.spesa) > 1000)
        FROM legacy FULL JOIN new USING (year, paese)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0


@pytest.mark.skipif(
    not (VIVIENDA_LEGACY.exists() and VIVIENDA_CLEAN.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_vivienda_clean_matches_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT
                TIME_PERIOD_CODE AS periodo_code,
                INTERVALOS_PLAZAS_CODE AS intervalo_code,
                MEDIDAS_CODE AS medida_code,
                OBS_VALUE AS valor
            FROM read_parquet('{VIVIENDA_LEGACY.as_posix()}')
        ),
        new AS (
            SELECT periodo_code, intervalo_code, medida_code, valor
            FROM read_parquet('{VIVIENDA_CLEAN.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE new.periodo_code IS NULL),
            count(*) FILTER (
                WHERE legacy.periodo_code IS NOT NULL AND new.periodo_code IS NOT NULL
                  AND legacy.periodo_code NOT IN ('2026-M05', '2026-M06')
                  AND legacy.valor IS DISTINCT FROM new.valor
            )
        FROM legacy FULL JOIN new USING (periodo_code, intervalo_code, medida_code)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0


@pytest.mark.skipif(
    not (VIVIENDA_LEGACY.exists() and VIVIENDA_MART.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_vivienda_monthly_mart_matches_legacy_pivot() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT
                try_cast(regexp_extract(TIME_PERIOD_CODE, '(\\d{{4}})', 1) AS INTEGER) AS year,
                try_cast(regexp_extract(TIME_PERIOD_CODE, 'M(\\d{{2}})', 1) AS INTEGER) AS month,
                round(avg(CASE WHEN MEDIDAS_CODE='VIVIENDAS_VACACIONALES_DISPONIBLES' THEN OBS_VALUE END)) AS viviendas_disp,
                round(avg(CASE WHEN MEDIDAS_CODE='VIVIENDAS_VACACIONALES_RESERVADAS' THEN OBS_VALUE END)) AS viviendas_reserv,
                round(avg(CASE WHEN MEDIDAS_CODE='PLAZAS_DISPONIBLES' THEN OBS_VALUE END)) AS plazas_disp,
                round(avg(CASE WHEN MEDIDAS_CODE='ESTANCIA_MEDIA_VIVIENDA_VACACIONAL' THEN OBS_VALUE END), 2) AS estancia_media,
                round(avg(CASE WHEN MEDIDAS_CODE='INGRESOS_TOTALES' THEN OBS_VALUE END), 0) AS ingresos,
                round(avg(CASE WHEN MEDIDAS_CODE='TASA_VIVIENDA_RESERVADA' THEN OBS_VALUE END), 1) AS tasa_reserva
            FROM read_parquet('{VIVIENDA_LEGACY.as_posix()}')
            WHERE INTERVALOS_PLAZAS_CODE = '_T'
            GROUP BY 1, 2
        ),
        new AS (
            SELECT
                year, month, viviendas_disp, viviendas_reserv, plazas_disp,
                estancia_media, ingresos, tasa_reserva
            FROM read_parquet('{VIVIENDA_MART.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE new.year IS NULL),
            count(*) FILTER (
                WHERE legacy.year IS NOT NULL AND new.year IS NOT NULL
                  AND NOT (legacy.year = 2026 AND legacy.month IN (5, 6))
                  AND (
                      legacy.viviendas_disp IS DISTINCT FROM new.viviendas_disp
                      OR legacy.viviendas_reserv IS DISTINCT FROM new.viviendas_reserv
                      OR legacy.plazas_disp IS DISTINCT FROM new.plazas_disp
                      OR legacy.estancia_media IS DISTINCT FROM new.estancia_media
                      OR legacy.ingresos IS DISTINCT FROM new.ingresos
                      OR legacy.tasa_reserva IS DISTINCT FROM new.tasa_reserva
                  )
            )
        FROM legacy FULL JOIN new USING (year, month)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0
