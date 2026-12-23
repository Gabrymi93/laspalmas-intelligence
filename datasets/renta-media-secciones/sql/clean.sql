-- clean.sql — indicadores de renta media y mediana por seccion censal (ISTAC E30325A_000054)
-- Se filtra el municipio 35016; el codigo territorial tiene formato 20240101_35016_D01_S001.

SELECT
    cast_int(year) AS year,
    normalize_string("TERRITORIO#es") AS territorio,
    normalize_string("TERRITORIO_CODE") AS territorio_code,
    regexp_extract("TERRITORIO_CODE", 'D\d+_S\d+', 0) AS seccion_code,
    normalize_string("MEDIDAS#es") AS medida,
    normalize_string("MEDIDAS_CODE") AS medida_code,
    cast_double(OBS_VALUE) AS valor,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("UNIDAD_MEDIDA#es") AS unidad_medida,
    cast_double("MULTIPLICADOR_UNIDAD#es") AS multiplicador_unidad
FROM raw_input
WHERE
    contains(normalize_string("TERRITORIO_CODE"), '_35016_')
    AND normalize_string("TERRITORIO_CODE") IS NOT NULL
