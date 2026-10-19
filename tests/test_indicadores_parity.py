from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "parquet" / "poblacion" / "indicadores_demograficos.parquet"
NEW = (
    ROOT
    / "artifacts"
    / "clean"
    / "indicadores-demograficos"
    / "2022"
    / "indicadores_demograficos_2022_clean.parquet"
)


@pytest.mark.skipif(
    not (LEGACY.exists() and NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_indicadores_values_match_legacy() -> None:
    con = duckdb.connect()
    legacy_columns = [
        r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{LEGACY.as_posix()}'").fetchall()
    ]
    new_columns = {
        r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{NEW.as_posix()}'").fetchall()
    }
    numeric_columns = [
        c
        for c in legacy_columns
        if c not in {"date", "granularidad", "geocode", "gcd_isla", "gcd_gcomarca", "gcd_comarca"}
        and c in new_columns
    ]
    assert numeric_columns, "no hay columnas comparables"

    mismatches = ", ".join(
        f"count(*) FILTER (WHERE n.{c} IS DISTINCT FROM o.{c})" for c in numeric_columns
    )
    total = con.execute(
        f"""
        WITH o AS (
            SELECT year(CAST(date AS DATE)) AS year, * EXCLUDE (date)
            FROM read_parquet('{LEGACY.as_posix()}')
        ),
        n AS (
            SELECT * FROM read_parquet('{NEW.as_posix()}')
        )
        SELECT {mismatches}
        FROM o FULL JOIN n USING (year)
        """
    ).fetchone()
    con.close()
    assert sum(total) == 0, f"mismatches por columna: {dict(zip(numeric_columns, total))}"
