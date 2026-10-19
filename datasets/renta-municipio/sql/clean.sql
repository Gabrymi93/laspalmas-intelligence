-- clean.sql — renta bruta media por municipio (ISTAC E30325A_000002)
-- Se conserva solo el municipio 35016.

SELECT
    cast_int("TIME_PERIOD_CODE") AS year,
    normalize_string("TERRITORIO#es") AS territorio,
    normalize_string("TERRITORIO_CODE") AS territorio_code,
    normalize_string("MEDIDAS#es") AS medida,
    normalize_string("MEDIDAS_CODE") AS medida_code,
    cast_double(OBS_VALUE) AS valor,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion
FROM raw_input
WHERE normalize_string("TERRITORIO_CODE") = '35016'
