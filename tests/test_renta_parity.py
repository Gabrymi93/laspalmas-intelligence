from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
MUNI_LEGACY = ROOT / "parquet" / "economia" / "renta_municipio_lpgc.parquet"
MUNI_NEW = ROOT / "artifacts" / "mart" / "renta-municipio" / "2024" / "mart_renta_municipio.parquet"
SECCIONES_LEGACY = ROOT / "parquet" / "economia" / "renta_secciones_lpgc.parquet"
SECCIONES_NEW = (
    ROOT / "artifacts" / "clean" / "renta-secciones" / "2023" / "renta_secciones_2023_clean.parquet"
)


@pytest.mark.skipif(
    not (MUNI_LEGACY.exists() and MUNI_NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_renta_municipio_matches_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT
                year,
                max(CASE WHEN medida_code='SUELDOS_SALARIOS' THEN valor END) AS sueldos,
                max(CASE WHEN medida_code='PENSIONES' THEN valor END) AS pensiones,
                max(CASE WHEN medida_code='PRESTACIONES_DESEMPLEO' THEN valor END) AS prest_desempleo,
                max(CASE WHEN medida_code='OTRAS_PRESTACIONES' THEN valor END) AS otras_prestaciones,
                max(CASE WHEN medida_code='OTROS_INGRESOS' THEN valor END) AS otros_ingresos
            FROM read_parquet('{MUNI_LEGACY.as_posix()}')
            GROUP BY year
        ),
        new AS (
            SELECT year, sueldos, pensiones, prest_desempleo, otras_prestaciones, otros_ingresos
            FROM read_parquet('{MUNI_NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE new.year IS NULL),
            count(*) FILTER (
                WHERE legacy.year IS NOT NULL AND new.year IS NOT NULL
                  AND (
                      legacy.sueldos IS DISTINCT FROM new.sueldos
                      OR legacy.pensiones IS DISTINCT FROM new.pensiones
                      OR legacy.prest_desempleo IS DISTINCT FROM new.prest_desempleo
                      OR legacy.otras_prestaciones IS DISTINCT FROM new.otras_prestaciones
                      OR legacy.otros_ingresos IS DISTINCT FROM new.otros_ingresos
                  )
            )
        FROM legacy FULL JOIN new USING (year)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0


@pytest.mark.skipif(
    not (SECCIONES_LEGACY.exists() and SECCIONES_NEW.exists()),
    reason="paridad disponible solo durante la transicion legacy -> artifacts",
)
def test_renta_secciones_match_legacy() -> None:
    con = duckdb.connect()
    checks = con.execute(
        f"""
        WITH legacy AS (
            SELECT year, seccion_code, medida_code, valor
            FROM read_parquet('{SECCIONES_LEGACY.as_posix()}')
        ),
        new AS (
            SELECT year, seccion_code, medida_code, valor
            FROM read_parquet('{SECCIONES_NEW.as_posix()}')
        )
        SELECT
            count(*) FILTER (WHERE legacy.year IS NULL),
            count(*) FILTER (WHERE new.year IS NULL),
            count(*) FILTER (WHERE legacy.valor IS DISTINCT FROM new.valor)
        FROM legacy FULL JOIN new USING (year, seccion_code, medida_code)
        """
    ).fetchone()
    con.close()
    assert sum(checks) == 0
