-- clean.sql — empresas por estrato de asalariados (ISTAC E58028A_000005)
-- Se conserva solo el municipio 35016 (Las Palmas de Gran Canaria).
-- `periodo_code` puede ser anual (`2012`) o con mes (`2012-M03`):
-- year siempre se deriva; month solo cuando existe.

SELECT
    normalize_string("TIME_PERIOD_CODE") AS periodo_code,
    normalize_string("TIME_PERIOD#es") AS periodo,
    cast_int(substr("TIME_PERIOD_CODE", 1, 4)) AS year,
    CASE
        WHEN substr("TIME_PERIOD_CODE", 5, 2) = '-M'
            THEN cast_int(substr("TIME_PERIOD_CODE", 7, 2))
    END AS month,
    normalize_string("TERRITORIO#es") AS territorio,
    cast_int(TERRITORIO_CODE) AS territorio_code,
    replace(normalize_string("INTERVALOS_ASALARIADOS#es"), chr(160), ' ') AS estrato,
    normalize_string("INTERVALOS_ASALARIADOS_CODE") AS estrato_code,
    CASE normalize_string("INTERVALOS_ASALARIADOS_CODE")
        WHEN '_T' THEN 'Total'
        WHEN '1T9' THEN '1-9 asalariados'
        WHEN '10T49' THEN '10-49 asalariados'
        WHEN '50T249' THEN '50-249 asalariados'
        WHEN 'GE250' THEN '250+ asalariados'
    END AS estrato_label,
    normalize_string("MEDIDAS#es") AS medida,
    normalize_string("MEDIDAS_CODE") AS medida_code,
    cast_double(OBS_VALUE) AS valor,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
    normalize_string("NOTAS_OBSERVACION#es") AS notas_observacion
FROM raw_input
WHERE
    cast_int(TERRITORIO_CODE) = 35016
    AND normalize_string("TIME_PERIOD_CODE") IS NOT NULL
