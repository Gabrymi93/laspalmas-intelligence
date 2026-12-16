-- clean.sql — viviendas vacacionales en LPGC (ISTAC C00065A_000061)
-- Se filtra el municipio 35016; se conservan las 6 medidas y el intervalo.

SELECT
    normalize_string("TIME_PERIOD_CODE") AS periodo_code,
    normalize_string("TIME_PERIOD#es") AS periodo,
    cast_int(substr("TIME_PERIOD_CODE", 1, 4)) AS year,
    cast_int(substr("TIME_PERIOD_CODE", 7, 2)) AS month,
    normalize_string("INTERVALOS_PLAZAS#es") AS intervalo,
    normalize_string("INTERVALOS_PLAZAS_CODE") AS intervalo_code,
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
