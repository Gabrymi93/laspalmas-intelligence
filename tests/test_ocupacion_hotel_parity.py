from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "parquet" / "turismo" / "occupazione_hotel_lpgc.parquet"
NEW = (
    ROOT
    / "artifacts"
    / "mart"
    / "turismo-ocupacion-hotel"
    / "2026"
    / "mart_ocupacion_hotel.parquet"
)


@pytest.mark.skipif(
    not (LEGACY.exists() and NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_ocupacion_hotel_values_match_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT
                anno AS year,
                "ALOJAMIENTO_TURISTICO_CATEGORIA#es" AS categoria,
                OBS_VALUE AS ocupacion_pct
            FROM read_parquet('{LEGACY.as_posix()}')
        ),
        new AS (
            SELECT year, categoria, ocupacion_pct
            FROM read_parquet('{NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE new.year IS NULL),
            -- La versión 1.73 revisa ligeramente 2009-2022 (redondeo) y completa
            -- 2023 con los 12 meses; se exige tolerancia 0.5 en 2009-2022.
            count(*) FILTER (
                WHERE legacy.year IS NOT NULL AND new.year IS NOT NULL
                  AND legacy.year <= 2022
                  AND abs(legacy.ocupacion_pct - new.ocupacion_pct) > 0.5
            )
        FROM legacy FULL JOIN new USING (year, categoria)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0
