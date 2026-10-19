-- clean.sql — gasto turistico por pais de residencia (ISTAC C00028A_000382)
-- Se filtra la medida GASTO y los periodos anuales (codigo de 4 digitos).

SELECT
    normalize_string("TIME_PERIOD_CODE") AS periodo_code,
    normalize_string("TIME_PERIOD#es") AS periodo,
    cast_int("TIME_PERIOD_CODE") AS year,
    normalize_string("TERRITORIO#es") AS territorio,
    normalize_string("TERRITORIO_CODE") AS territorio_code,
    normalize_string("PAIS_RESIDENCIA#es") AS paese,
    normalize_string("PAIS_RESIDENCIA_CODE") AS paese_code,
    normalize_string("MEDIDAS#es") AS medida,
    normalize_string("MEDIDAS_CODE") AS medida_code,
    cast_double(OBS_VALUE) AS valor,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
    normalize_string("NOTAS_OBSERVACION#es") AS notas_observacion
FROM raw_input
WHERE
    normalize_string("MEDIDAS_CODE") = 'GASTO'
    AND length(normalize_string("TIME_PERIOD_CODE")) = 4
    AND normalize_string("PAIS_RESIDENCIA_CODE") IS NOT NULL
