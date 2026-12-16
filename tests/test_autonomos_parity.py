from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
AUTONOMOS_LEGACY = ROOT / "parquet" / "economia" / "autonomos_lpgc.parquet"
AUTONOMOS_NEW = ROOT / "artifacts" / "clean" / "autonomos" / "2026" / "autonomos_2026_clean.parquet"
SECTORES_LEGACY = ROOT / "parquet" / "economia" / "autonomos_sectores_lpgc.parquet"
SECTORES_NEW = (
    ROOT
    / "artifacts"
    / "clean"
    / "autonomos-sectores"
    / "2026"
    / "autonomos_sectores_2026_clean.parquet"
)


@pytest.mark.skipif(
    not (AUTONOMOS_LEGACY.exists() and AUTONOMOS_NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_autonomos_values_match_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT periodo_code, fuente, periodo, valor, year
            FROM read_parquet('{AUTONOMOS_LEGACY.as_posix()}')
            WHERE NOT (fuente = 'C00069A' AND year = 2025)
        ),
        new AS (
            SELECT periodo_code, fuente, periodo, valor, year
            FROM read_parquet('{AUTONOMOS_NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE new.periodo_code IS NULL),
            count(*) FILTER (
                WHERE legacy.periodo_code IS NOT NULL AND new.periodo_code IS NOT NULL
                  AND legacy.valor IS DISTINCT FROM new.valor
            ),
            count(*) FILTER (
                WHERE legacy.periodo_code IS NOT NULL AND new.periodo_code IS NOT NULL
                  AND legacy.periodo IS DISTINCT FROM new.periodo
            ),
            count(*) FILTER (
                WHERE legacy.periodo_code IS NOT NULL AND new.periodo_code IS NOT NULL
                  AND legacy.year IS DISTINCT FROM new.year
            )
        FROM legacy FULL JOIN new USING (periodo_code, fuente)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0


@pytest.mark.skipif(not AUTONOMOS_NEW.exists(), reason="artifact no publicado")
def test_autonomos_single_source_per_year() -> None:
    con = duckdb.connect()
    mixed = con.execute(
        f"""
        SELECT year, count(DISTINCT fuente)
        FROM read_parquet('{AUTONOMOS_NEW.as_posix()}')
        GROUP BY year
        HAVING count(DISTINCT fuente) > 1
        """
    ).fetchall()
    con.close()
    assert mixed == []


@pytest.mark.skipif(
    not (SECTORES_LEGACY.exists() and SECTORES_NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_autonomos_sectores_values_match_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT periodo_code, sector_code, sector, valor, year
            FROM read_parquet('{SECTORES_LEGACY.as_posix()}')
        ),
        new AS (
            SELECT periodo_code, sector_code, sector, valor, year
            FROM read_parquet('{SECTORES_NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE legacy.periodo_code IS NULL),
            count(*) FILTER (WHERE new.periodo_code IS NULL),
            count(*) FILTER (WHERE legacy.valor IS DISTINCT FROM new.valor),
            count(*) FILTER (WHERE legacy.sector IS DISTINCT FROM new.sector),
            count(*) FILTER (WHERE legacy.year IS DISTINCT FROM new.year)
        FROM legacy FULL JOIN new USING (periodo_code, sector_code)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0
