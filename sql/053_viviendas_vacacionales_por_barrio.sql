-- Viviendas vacacionales georreferenciadas por barrio (top 15)
-- Fuente: Registro General Turístico de Canarias (corte 2026-12-23), solo registros
-- con coordenadas válidas dentro de Las Palmas de Gran Canaria. Es un mínimo:
-- no incluye los registros sin coordenadas válidas.
WITH vv_pts AS (
    SELECT establecimiento_id, ST_Point(longitud, latitud) AS geom
    FROM read_parquet('artifacts/clean/registro-viviendas-vacacionales/2026/viviendas_vacacionales_registro_2026_clean.parquet')
    WHERE tiene_coordenadas AND coord_en_gran_canaria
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
