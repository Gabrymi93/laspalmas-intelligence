-- clean.sql — autonomos (ISTAC E58015B + C00069A)
-- Las dos fuentes tienen esquemas distintos y se unen por nombre en raw_input.
-- `fuente` se deriva de la columna presente en cada fuente.
-- E58015B aporta 2010-2025 (mensual); C00069A aporta 2026 (trimestral).
-- El corte es por ano para no mezclar dos fuentes en la media anual.

WITH base AS (
    SELECT
        *,
        CASE
            WHEN normalize_string(LUGAR_COTIZACION_CODE) IS NOT NULL THEN 'E58015B'
            ELSE 'C00069A'
        END AS fuente
    FROM raw_input
    WHERE
        (
            normalize_string(LUGAR_COTIZACION_CODE) = '35016'
            AND normalize_string(SITUACION_EMPLEO_CODE) = 'EMPLEOS_CUENTA_PROPIA'
            AND normalize_string(ACTIVIDAD_ECONOMICA_CODE) = '_T'
            AND normalize_string(SEXO_CODE) = '_T'
        )
        OR (
            normalize_string(TERRITORIO_CODE) = '35016'
            AND normalize_string(SITUACION_LABORAL_REGISTRADA_CODE) = 'SELF_REG'
            AND normalize_string(SEXO_CODE) = '_T'
        )
),
normalized AS (
    SELECT
        normalize_string("TIME_PERIOD_CODE") AS periodo_code,
        normalize_string("TIME_PERIOD#es") AS periodo,
        cast_int(substr("TIME_PERIOD_CODE", 1, 4)) AS year,
        CASE
            WHEN substr("TIME_PERIOD_CODE", 5, 2) = '-M'
                THEN cast_int(substr("TIME_PERIOD_CODE", 7, 2))
        END AS month,
        CASE
            WHEN substr("TIME_PERIOD_CODE", 5, 2) = '-Q'
                THEN cast_int(substr("TIME_PERIOD_CODE", 7, 2))
        END AS quarter,
        cast_double(OBS_VALUE) AS valor,
        fuente,
        'autonomos' AS tipo,
        normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
        normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
        normalize_string("NOTAS_OBSERVACION#es") AS notas_observacion
    FROM base
    WHERE
        (fuente = 'E58015B' AND cast_int(substr("TIME_PERIOD_CODE", 1, 4)) <= 2025)
        OR (fuente = 'C00069A' AND cast_int(substr("TIME_PERIOD_CODE", 1, 4)) >= 2026)
)
SELECT
    periodo_code,
    periodo,
    year,
    month,
    quarter,
    valor,
    fuente,
    tipo,
    estado_observacion,
    confidencialidad_observacion,
    notas_observacion
FROM normalized
QUALIFY row_number() OVER (PARTITION BY periodo_code, tipo ORDER BY fuente) = 1
ORDER BY year, periodo_code
