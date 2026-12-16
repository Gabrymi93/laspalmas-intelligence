-- clean.sql — pernoctaciones mensuales en Gran Canaria (ISTAC C00065A_000063)
-- Se filtra la medida PERNOCTACIONES y la isla de Gran Canaria.

SELECT
    normalize_string("TIME_PERIOD_CODE") AS periodo_code,
    normalize_string("TIME_PERIOD#es") AS periodo,
    cast_int(substr("TIME_PERIOD_CODE", 1, 4)) AS year,
    cast_int(substr("TIME_PERIOD_CODE", 7, 2)) AS month,
    normalize_string("TERRITORIO#es") AS territorio,
    cast_int(TERRITORIO_CODE) AS territorio_code,
    normalize_string("ALOJAMIENTO_TURISTICO_TIPO_CODE") AS tipo_code,
    normalize_string("NACIONALIDAD_CODE") AS nazionalita_code,
    normalize_string("MEDIDAS#es") AS medida,
    normalize_string("MEDIDAS_CODE") AS medida_code,
    cast_double(OBS_VALUE) AS valor,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
    normalize_string("NOTAS_OBSERVACION#es") AS notas_observacion
FROM raw_input
WHERE
    normalize_string("TERRITORIO#es") = 'Gran Canaria'
    AND normalize_string("MEDIDAS_CODE") = 'PERNOCTACIONES'
    AND normalize_string("TIME_PERIOD_CODE") IS NOT NULL
