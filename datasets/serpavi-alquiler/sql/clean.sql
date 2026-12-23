-- clean.sql — SERPAVI: alquiler de vivienda habitual por seccion censal (MIVAU)
-- Se lee la hoja "Secciones censales" del workbook 2011-2024 y se filtra el
-- municipio 35016 (Las Palmas de Gran Canaria). La hoja viene en formato ancho:
-- una columna por metrica y ano (p. ej. ALQM2_LV_M_VC_23).

WITH filtered AS (
    SELECT
        CPRO,
        LITPRO,
        CUMUN,
        LITMUN,
        CUSEC,
        COLUMNS(* EXCLUDE (CPRO, LITPRO, CUMUN, LITMUN, CUSEC))::VARCHAR
    FROM raw_input
    WHERE CAST(CUMUN AS VARCHAR) = '35016'
),
unpivoted AS (
    UNPIVOT filtered
    ON COLUMNS(* EXCLUDE (CPRO, LITPRO, CUMUN, LITMUN, CUSEC))
    INTO NAME metric_year VALUE valor_raw
),
parsed AS (
    SELECT
        CAST(CPRO AS VARCHAR) AS cpro,
        normalize_string(LITPRO) AS litpro,
        CAST(CUMUN AS VARCHAR) AS cumun,
        normalize_string(LITMUN) AS litmun,
        CAST(CUSEC AS VARCHAR) AS cusec,
        regexp_extract(metric_year, '^(.+)_T?(VC|VU)_(\d{2})$', 1) AS metrica,
        regexp_extract(metric_year, '^(.+)_T?(VC|VU)_(\d{2})$', 2) AS tipo_vivienda,
        2000 + cast_int(regexp_extract(metric_year, '^(.+)_T?(VC|VU)_(\d{2})$', 3)) AS year,
        cast_double(valor_raw) AS valor,
        valor_raw
    FROM unpivoted
)
SELECT
    year,
    cpro,
    litpro,
    cumun,
    litmun,
    cusec,
    'D' || substr(cusec, 6, 2) || '_S' || substr(cusec, 8, 3) AS seccion_code,
    'D' || substr(cusec, 6, 2) AS distrito_code,
    metrica,
    tipo_vivienda,
    valor
FROM parsed
WHERE
    year IS NOT NULL
    AND metrica IS NOT NULL
    AND tipo_vivienda IS NOT NULL
    AND valor IS NOT NULL
    AND valor_raw IS NOT NULL
    AND TRIM(valor_raw) <> ''
