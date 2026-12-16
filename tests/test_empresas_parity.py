from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "parquet" / "economia" / "empresas_lpgc.parquet"
NEW = (
    ROOT
    / "artifacts"
    / "clean"
    / "empresas-estrato"
    / "2026"
    / "empresas_estrato_2026_clean.parquet"
)


@pytest.mark.skipif(
    not (LEGACY.exists() and NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_empresas_values_match_legacy() -> None:
    con = duckdb.connect()
    mismatches = con.execute(
        f"""
        WITH legacy AS (
            SELECT periodo_code, estrato_code, medida_code, valor, estrato_label, year
            FROM read_parquet('{LEGACY.as_posix()}')
        ),
        new AS (
            SELECT periodo_code, estrato_code, medida_code, valor, estrato_label, year
            FROM read_parquet('{NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE new.periodo_code IS NULL),
            count(*) FILTER (
                WHERE legacy.periodo_code IS NOT NULL AND new.periodo_code IS NOT NULL
                  AND legacy.valor IS DISTINCT FROM new.valor
            ),
            count(*) FILTER (
                WHERE legacy.periodo_code IS NOT NULL AND new.periodo_code IS NOT NULL
                  AND legacy.estrato_label IS DISTINCT FROM new.estrato_label
            ),
            count(*) FILTER (
                WHERE legacy.periodo_code IS NOT NULL AND new.periodo_code IS NOT NULL
                  AND legacy.year IS DISTINCT FROM new.year
            )
        FROM legacy FULL JOIN new USING (periodo_code, estrato_code, medida_code)
        """
    ).fetchone()
    con.close()
    assert sum(mismatches) == 0


@pytest.mark.skipif(not NEW.exists(), reason="artifact no publicado")
def test_estrato_labels_normalize_nbsp() -> None:
    con = duckdb.connect()
    bad = con.execute(
        f"""
        SELECT count(*) FROM read_parquet('{NEW.as_posix()}')
        WHERE contains(estrato, chr(160))
        """
    ).fetchone()[0]
    con.close()
    assert bad == 0
