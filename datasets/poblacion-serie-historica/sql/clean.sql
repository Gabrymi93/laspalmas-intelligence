-- clean.sql — poblacion serie historica (ISTAC C00025A_000002)
-- Se conserva solo el municipio 35016 (Las Palmas de Gran Canaria).
-- Columnas descartadas: CONFIDENCIALIDAD_OBSERVACION#es y NOTAS_OBSERVACION#es
-- estan vacias en el 100% de las filas del municipio (verificado sobre el RAW).
-- ESTADO_OBSERVACION si aporta informacion: marca los valores no disponibles.

SELECT
    cast_int(TIME_PERIOD_CODE) AS year,
    normalize_string(MEDIDAS_CODE) AS measure_code,
    normalize_string("MEDIDAS#es") AS measure,
    cast_double(OBS_VALUE) AS value,
    normalize_string("TERRITORIO#es") AS territorio,
    cast_int(TERRITORIO_CODE) AS territorio_code,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string(ESTADO_OBSERVACION_CODE) AS estado_observacion_code
FROM raw_input
WHERE
    normalize_string(TERRITORIO_CODE) = '35016'
    AND cast_int(TIME_PERIOD_CODE) IS NOT NULL
