-- Presión habitacional por sección censal (top 25)
-- Componentes: esfuerzo de alquiler (SERPAVI 2023 × renta neta del hogar ISTAC 2023)
-- y viviendas vacacionales georreferenciadas por 1.000 habitantes (registro VV corte 2026-12-23
-- + población 2022). El índice es la media de percentiles de ambos componentes entre las
-- secciones con datos. Las VV incluyen coordenadas del registro o geocodificadas
-- (CartoCiudad) dentro de LPGC: las que siguen sin coordenada no se reparten.
WITH vv_pts AS (
    SELECT establecimiento_id, ST_Point(longitud_final, latitud_final) AS geom
    FROM read_parquet('parquet/vivienda/viviendas_vacacionales_geocodificadas.parquet')
    WHERE latitud_final IS NOT NULL AND longitud_final IS NOT NULL AND coord_en_gran_canaria
),
vv_sec AS (
    SELECT ds.seccion_code, count(*) AS vv_georreferenciadas
    FROM vv_pts p
    JOIN read_parquet('parquet/geografia/secciones_lpgc.parquet') g
        ON ST_Contains(g.geometry, p.geom)
    JOIN read_parquet('parquet/geografia/dim_secciones.parquet') ds
        ON g.geocode = ds.geocode
    GROUP BY ds.seccion_code
),
alquiler_2023 AS (
    SELECT seccion_code, alquiler_mes_med, alquiler_m2_med
    FROM read_parquet('artifacts/mart/serpavi-alquiler/2024/mart_serpavi_alquiler_secciones.parquet')
    WHERE year = 2023 AND tipo_vivienda = 'VC'
),
renta_2023 AS (
    SELECT seccion_code, renta_neta_media_hogar
    FROM read_parquet('artifacts/mart/renta-media-secciones/2023/mart_renta_media_secciones.parquet')
    WHERE year = 2023
),
perfil AS (
    SELECT p.seccion_code,
        ds.label AS seccion_label,
        h.distrito_label,
        p.poblacion,
        COALESCE(v.vv_georreferenciadas, 0) AS vv_georreferenciadas,
        round(1000.0 * COALESCE(v.vv_georreferenciadas, 0) / NULLIF(p.poblacion, 0), 1) AS vv_georreferenciadas_por_1000_hab,
        a.alquiler_mes_med,
        a.alquiler_m2_med,
        r.renta_neta_media_hogar,
        round(100.0 * a.alquiler_mes_med * 12 / NULLIF(r.renta_neta_media_hogar, 0), 1) AS esfuerzo_pct
    FROM read_parquet('parquet/poblacion/poblacion_secciones.parquet') p
    JOIN read_parquet('parquet/geografia/dim_hierarchy.parquet') h
        ON p.seccion_code = h.seccion_code
    JOIN read_parquet('parquet/geografia/dim_secciones.parquet') ds
        ON p.geocode = ds.geocode
    LEFT JOIN vv_sec v ON p.seccion_code = v.seccion_code
    LEFT JOIN alquiler_2023 a ON p.seccion_code = a.seccion_code
    LEFT JOIN renta_2023 r ON p.seccion_code = r.seccion_code
),
scored AS (
    SELECT seccion_code,
        round(100.0 * (
            percent_rank() OVER (ORDER BY esfuerzo_pct)
            + percent_rank() OVER (ORDER BY vv_georreferenciadas_por_1000_hab)
        ) / 2.0, 1) AS indice_presion
    FROM perfil
    WHERE esfuerzo_pct IS NOT NULL AND vv_georreferenciadas_por_1000_hab IS NOT NULL
)
SELECT p.seccion_code,
    p.seccion_label,
    p.distrito_label,
    p.poblacion,
    p.vv_georreferenciadas,
    p.vv_georreferenciadas_por_1000_hab,
    p.alquiler_mes_med,
    p.alquiler_m2_med,
    p.esfuerzo_pct,
    s.indice_presion
FROM perfil p
LEFT JOIN scored s ON p.seccion_code = s.seccion_code
ORDER BY s.indice_presion DESC NULLS LAST, p.seccion_code
LIMIT 25;
