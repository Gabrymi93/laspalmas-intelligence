from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "parquet" / "empleo" / "paro_sexo_edad.parquet"
NEW = ROOT / "artifacts" / "clean" / "paro-sexo-edad" / "2026" / "paro_sexo_edad_2026_clean.parquet"


@pytest.mark.skipif(
    not (LEGACY.exists() and NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_paro_values_match_legacy() -> None:
    con = duckdb.connect()
    mismatches = con.execute(
        f"""
        WITH legacy AS (
            SELECT
                TIME_PERIOD_CODE AS periodo_code,
                SEXO_CODE AS sexo_code,
                EDAD_CODE AS edad_code,
                OBS_VALUE AS paro
            FROM read_parquet('{LEGACY.as_posix()}')
        ),
        new AS (
            SELECT periodo_code, sexo_code, edad_code, paro
            FROM read_parquet('{NEW.as_posix()}')
        )
        SELECT count(*)
        FROM legacy FULL JOIN new USING (periodo_code, sexo_code, edad_code)
        WHERE legacy.periodo_code IS NOT NULL AND new.periodo_code IS NOT NULL
          AND legacy.paro IS DISTINCT FROM new.paro
        """
    ).fetchone()[0]
    con.close()
    assert mismatches == 0


@pytest.mark.skipif(not NEW.exists(), reason="artifact no publicado")
def test_paro_observation_columns_are_empty() -> None:
    con = duckdb.connect()
    for column in (
        "estado_observacion",
        "confidencialidad_observacion",
        "notas_observacion",
    ):
        non_null = con.execute(
            f"""
            SELECT count(*) FILTER (WHERE {column} IS NOT NULL)
            FROM read_parquet('{NEW.as_posix()}')
            """
        ).fetchone()[0]
        assert non_null == 0, f"{column} tiene {non_null} valores no nulos"
    con.close()
