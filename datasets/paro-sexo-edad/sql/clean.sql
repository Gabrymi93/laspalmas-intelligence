-- clean.sql — paro registrado por sexo y grupo de edad (ISTAC E59021A_000008)
-- Se conserva solo el municipio 35016 (Las Palmas de Gran Canaria).
-- `periodo_code` tiene formato YYYY-Mnn; se derivan year y month para analisis.

SELECT
    normalize_string("TIME_PERIOD_CODE") AS periodo_code,
    normalize_string("TIME_PERIOD#es") AS periodo_label,
    cast_int(substr("TIME_PERIOD_CODE", 1, 4)) AS year,
    cast_int(substr("TIME_PERIOD_CODE", 7, 2)) AS month,
    normalize_string("TERRITORIO#es") AS territorio,
    cast_int(TERRITORIO_CODE) AS territorio_code,
    normalize_string("SEXO#es") AS sexo,
    normalize_string(SEXO_CODE) AS sexo_code,
    normalize_string("EDAD#es") AS edad,
    normalize_string(EDAD_CODE) AS edad_code,
    cast_bigint(OBS_VALUE) AS paro,
    normalize_string("ESTADO_OBSERVACION#es") AS estado_observacion,
    normalize_string("CONFIDENCIALIDAD_OBSERVACION#es") AS confidencialidad_observacion,
    normalize_string("NOTAS_OBSERVACION#es") AS notas_observacion
FROM raw_input
WHERE
    cast_int(TERRITORIO_CODE) = 35016
    AND normalize_string("TIME_PERIOD_CODE") IS NOT NULL
