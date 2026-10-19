from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "parquet" / "movilidad" / "atestados_acc.parquet"
NEW = (
    ROOT
    / "artifacts"
    / "clean"
    / "atestados-accidentes"
    / "2016"
    / "atestados_accidentes_2016_clean.parquet"
)


@pytest.mark.skipif(
    not (LEGACY.exists() and NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_atestados_overlap_values_match_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT
                DILIG AS dilig,
                year,
                COALESCE(VEHICULOS, " VEHICULOS") AS vehiculos,
                COALESCE(HERIDOS, " HERIDOS") AS heridos,
                COALESCE(DENUNCIAS, " DENUNCIAS") AS denuncias
            FROM read_parquet('{LEGACY.as_posix()}')
        ),
        new AS (
            SELECT dilig, year, vehiculos, heridos, denuncias
            FROM read_parquet('{NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE new.dilig IS NULL) AS only_old,
            count(*) FILTER (
                WHERE legacy.dilig IS NOT NULL AND new.dilig IS NOT NULL
                  AND legacy.vehiculos IS DISTINCT FROM new.vehiculos
            ) AS vehiculos_diff,
            count(*) FILTER (
                WHERE legacy.dilig IS NOT NULL AND new.dilig IS NOT NULL
                  AND legacy.heridos IS DISTINCT FROM new.heridos
            ) AS heridos_diff,
            count(*) FILTER (
                WHERE legacy.dilig IS NOT NULL AND new.dilig IS NOT NULL
                  AND legacy.denuncias IS DISTINCT FROM new.denuncias
            ) AS denuncias_diff
        FROM legacy FULL JOIN new USING (dilig, year)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0


@pytest.mark.skipif(not NEW.exists(), reason="artifact no publicado")
def test_atestados_text_is_normalized() -> None:
    con = duckdb.connect()
    for column in ("colision", "infr_cond"):
        bad = con.execute(
            f"""
            SELECT count(*) FROM read_parquet('{NEW.as_posix()}')
            WHERE {column} LIKE '%Ã%' OR {column} LIKE '%Ý%'
               OR {column} LIKE '%ß%' OR {column} LIKE '%±%'
            """
        ).fetchone()[0]
        assert bad == 0, f"{column} tiene {bad} valores con mojibake"
    con.close()
