-- clean.sql — tasa de ocupacion hotelera (ISTAC C00065A_000001)
-- Se conserva solo el municipio 35016 y la medida de ocupacion por habitacion.
-- Se mantienen todas las categorias y los valores nulos: la agregacion anual
-- y el filtrado de nulos se hacen en el MART.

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
    normalize_string("ALOJAMIENTO_TURISTICO_CATEGORIA#es") AS categoria,
    normalize_string("ALOJAMIENTO_TURISTICO_CATEGORIA_CODE") AS categoria_code,
    normalize_string("MEDIDAS#es") AS medida,
    normalize_string("MEDIDAS_CODE") AS medida_code,
    cast_double(OBS_VALUE) AS valor,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("ESTADO_OBSERVACION_CODE") AS estado_observacion_code,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION_CODE") AS confidencialidad_observacion_code,
    normalize_string("NOTAS_OBSERVACION#es") AS notas_observacion
FROM raw_input
WHERE
    cast_int(TERRITORIO_CODE) = 35016
    AND normalize_string("MEDIDAS_CODE") = 'TASA_OCUPACION_HABITACION'
    AND normalize_string("TIME_PERIOD_CODE") IS NOT NULL
