-- Alquiler mediano aproximado por distrito (2024)
-- Fuente: SERPAVI (MIVAU), secciones censales de Las Palmas de Gran Canaria.
-- Media ponderada por testigos de las medianas seccionales: no es la mediana
-- oficial del distrito, sino un indicador descriptivo.
WITH serpavi AS (
    SELECT *
    FROM read_parquet('artifacts/mart/serpavi-alquiler/2024/mart_serpavi_alquiler_secciones.parquet')
)
SELECT
    h.distrito_label AS distrito,
    count(*) AS secciones,
    sum(s.n_testigos) AS testigos,
    round(
        sum(s.alquiler_m2_med * s.n_testigos) / NULLIF(sum(s.n_testigos), 0),
        2
    ) AS alquiler_m2_med_pond,
    round(
        sum(s.alquiler_mes_med * s.n_testigos) / NULLIF(sum(s.n_testigos), 0),
        0
    ) AS alquiler_mes_med_pond
FROM serpavi AS s
JOIN read_parquet('parquet/geografia/dim_hierarchy.parquet') AS h
    ON s.seccion_code = h.seccion_code
WHERE
    s.year = (SELECT max(year) FROM serpavi)
    AND s.tipo_vivienda = 'VC'
    AND s.alquiler_m2_med IS NOT NULL
    AND s.n_testigos > 0
GROUP BY h.distrito_label
ORDER BY alquiler_m2_med_pond DESC;
