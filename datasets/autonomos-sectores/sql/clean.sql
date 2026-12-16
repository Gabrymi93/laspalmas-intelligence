-- clean.sql — autonomos por sector economico (ISTAC E58015B_000054)
-- Se conserva solo el municipio 35016 y la actividad economica desagregada.

SELECT
    normalize_string("TIME_PERIOD_CODE") AS periodo_code,
    normalize_string("TIME_PERIOD#es") AS periodo,
    cast_int(substr("TIME_PERIOD_CODE", 1, 4)) AS year,
    CASE
        WHEN substr("TIME_PERIOD_CODE", 5, 2) = '-M'
            THEN cast_int(substr("TIME_PERIOD_CODE", 7, 2))
    END AS month,
    normalize_string("ACTIVIDAD_ECONOMICA#es") AS sector,
    normalize_string("ACTIVIDAD_ECONOMICA_CODE") AS sector_code,
    cast_double(OBS_VALUE) AS valor,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
    normalize_string("NOTAS_OBSERVACION#es") AS notas_observacion
FROM raw_input
WHERE
    normalize_string("LUGAR_COTIZACION_CODE") = '35016'
    AND normalize_string("SITUACION_EMPLEO_CODE") = 'EMPLEOS_CUENTA_PROPIA'
    AND normalize_string("ACTIVIDAD_ECONOMICA_CODE") != '_T'
    AND normalize_string("SEXO_CODE") = '_T'
