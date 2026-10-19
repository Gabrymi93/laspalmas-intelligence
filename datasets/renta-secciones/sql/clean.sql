-- clean.sql — renta bruta media por seccion censal (ISTAC E30325A)
-- Un cubo por ano; `year` viene inyectado desde la fuente.
-- TERRITORIO_CODE tiene formato 20160101_35016_D01_S001.

SELECT
    cast_int(year) AS year,
    normalize_string("TERRITORIO#es") AS territorio,
    normalize_string("TERRITORIO_CODE") AS territorio_code,
    regexp_extract("TERRITORIO_CODE", 'D\d+_S\d+', 0) AS seccion_code,
    normalize_string("MEDIDAS#es") AS medida,
    normalize_string("MEDIDAS_CODE") AS medida_code,
    cast_double(OBS_VALUE) AS valor,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION_CODE") AS confidencialidad_observacion_code,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("UNIDAD_MEDIDA#es") AS unidad_medida,
    cast_double("MULTIPLICADOR_UNIDAD#es") AS multiplicador_unidad
FROM raw_input
WHERE contains(normalize_string("TERRITORIO_CODE"), '_35016_')
