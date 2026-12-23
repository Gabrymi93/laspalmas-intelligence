-- Esfuerzo de alquiler por distrito (2023)
-- Relaciona el alquiler mediano mensual (SERPAVI) con la renta neta media
-- del hogar por seccion censal (ISTAC). Porcentaje indicativo.
WITH alquiler AS (
    SELECT *
    FROM read_parquet('artifacts/mart/serpavi-alquiler/2024/mart_serpavi_alquiler_secciones.parquet')
),
renta AS (
    SELECT *
    FROM read_parquet('artifacts/mart/renta-media-secciones/2023/mart_renta_media_secciones.parquet')
),
secciones AS (
    SELECT
        s.seccion_code,
        h.distrito_label,
        s.alquiler_mes_med,
        r.renta_neta_media_hogar,
        round(100.0 * s.alquiler_mes_med * 12 / NULLIF(r.renta_neta_media_hogar, 0), 1) AS esfuerzo_pct
    FROM alquiler AS s
    JOIN renta AS r
        ON s.seccion_code = r.seccion_code
       AND r.year = 2023
    JOIN read_parquet('parquet/geografia/dim_hierarchy.parquet') AS h
        ON s.seccion_code = h.seccion_code
    WHERE
        s.year = 2023
        AND s.tipo_vivienda = 'VC'
        AND s.alquiler_mes_med IS NOT NULL
        AND r.renta_neta_media_hogar > 0
)
SELECT
    distrito_label AS distrito,
    count(*) AS secciones,
    round(median(alquiler_mes_med)) AS alquiler_mes_med,
    round(median(renta_neta_media_hogar)) AS renta_neta_hogar_med,
    round(median(esfuerzo_pct), 1) AS esfuerzo_pct_mediano
FROM secciones
GROUP BY distrito_label
ORDER BY esfuerzo_pct_mediano DESC;
