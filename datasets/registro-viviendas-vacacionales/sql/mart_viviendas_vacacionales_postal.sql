-- Resumen de viviendas vacacionales registradas por codigo postal.
-- Incluye los registros sin codigo postal valido bajo 'SIN_CP' para no perder el total.

SELECT
    COALESCE(codigo_postal, 'SIN_CP') AS codigo_postal,
    count(*) AS viviendas,
    sum(COALESCE(plazas, 0)) AS plazas,
    count(*) FILTER (WHERE tiene_coordenadas) AS con_coordenadas,
    count(*) FILTER (WHERE coord_en_gran_canaria) AS coord_en_gran_canaria,
    round(100.0 * count(*) FILTER (WHERE tiene_coordenadas) / count(*), 1) AS pct_con_coordenadas
FROM clean_input
GROUP BY 1
ORDER BY viviendas DESC, codigo_postal
