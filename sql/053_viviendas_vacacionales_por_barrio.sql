-- Viviendas vacacionales georreferenciadas por barrio (top 15)
-- Fuente: Registro General Turístico de Canarias (corte 2026-12-23), coordenadas
-- del registro o geocodificadas (CartoCiudad) dentro de Las Palmas de Gran Canaria.
-- Es un mínimo: no incluye los registros que siguen sin coordenada útil.
WITH vv_pts AS (
    SELECT establecimiento_id, ST_Point(longitud_final, latitud_final) AS geom
    FROM read_parquet('parquet/vivienda/viviendas_vacacionales_geocodificadas.parquet')
    WHERE latitud_final IS NOT NULL AND longitud_final IS NOT NULL AND coord_en_gran_canaria
)
SELECT
    b.label AS barrio,
    count(*) AS vv_georreferenciadas
FROM vv_pts p
JOIN read_parquet('parquet/geografia/barrios_lpgc.parquet') b
    ON ST_Contains(b.geometry, p.geom)
GROUP BY b.label
ORDER BY vv_georreferenciadas DESC, barrio
LIMIT 15;
