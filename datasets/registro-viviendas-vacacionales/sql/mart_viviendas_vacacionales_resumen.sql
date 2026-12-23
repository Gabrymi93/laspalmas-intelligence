-- Totales de viviendas vacacionales registradas en Las Palmas de Gran Canaria.
-- Corte del Registro General Turistico de Canarias.

SELECT
    count(*) AS viviendas,
    sum(COALESCE(plazas, 0)) AS plazas,
    count(*) FILTER (WHERE tiene_coordenadas) AS con_coordenadas,
    count(*) FILTER (WHERE coord_en_gran_canaria) AS coord_en_gran_canaria,
    round(100.0 * count(*) FILTER (WHERE tiene_coordenadas) / count(*), 1) AS pct_con_coordenadas
FROM clean_input
