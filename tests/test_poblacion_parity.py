from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "parquet" / "poblacion" / "poblacion_serie_historica.parquet"
NEW = (
    ROOT
    / "artifacts"
    / "clean"
    / "poblacion-serie-historica"
    / "2026"
    / "poblacion_serie_historica_2026_clean.parquet"
)
RAW = (
    ROOT
    / "out"
    / "data"
    / "raw"
    / "poblacion_serie_historica"
    / "2026"
    / "istac_poblacion_municipios.csv"
)


@pytest.mark.skipif(
    not (LEGACY.exists() and NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_poblacion_values_match_legacy() -> None:
    con = duckdb.connect()
    mismatches = con.execute(
        f"""
        WITH legacy AS (
            SELECT year, measure_code, value FROM read_parquet('{LEGACY.as_posix()}')
        ),
        new AS (
            SELECT year, measure_code, value FROM read_parquet('{NEW.as_posix()}')
        )
        SELECT count(*)
        FROM legacy FULL JOIN new USING (year, measure_code)
        WHERE legacy.year IS NOT NULL AND new.year IS NOT NULL
          AND legacy.value IS DISTINCT FROM new.value
        """
    ).fetchone()[0]
    con.close()
    assert mismatches == 0


@pytest.mark.skipif(
    not RAW.exists(),
    reason="RAW local no disponible (out/ no se commitea)",
)
def test_dropped_raw_columns_are_empty() -> None:
    con = duckdb.connect()
    for column in ("NOTAS_OBSERVACION#es", "CONFIDENCIALIDAD_OBSERVACION#es"):
        non_null = con.execute(
            f"""
            SELECT count(*) FILTER (WHERE "{column}" IS NOT NULL)
            FROM read_csv_auto('{RAW.as_posix()}')
            WHERE TERRITORIO_CODE = '35016'
            """
        ).fetchone()[0]
        assert non_null == 0, f"{column} tiene {non_null} valores no nulos"
    con.close()


@pytest.mark.skipif(not NEW.exists(), reason="artifact no publicado")
def test_estado_observacion_is_preserved() -> None:
    con = duckdb.connect()
    non_null = con.execute(
        f"""
        SELECT count(*) FILTER (WHERE estado_observacion IS NOT NULL)
        FROM read_parquet('{NEW.as_posix()}')
        """
    ).fetchone()[0]
    con.close()
    assert non_null == 6
