-- Viviendas vacacionales registradas en LPGC por codigo postal (top 15)
-- Fuente: Registro General Turistico de Canarias (snapshot 2026-12-23).
SELECT
    codigo_postal,
    viviendas,
    plazas,
    con_coordenadas,
    coord_en_gran_canaria,
    pct_con_coordenadas
FROM read_parquet('artifacts/mart/registro-viviendas-vacacionales/2026/mart_viviendas_vacacionales_postal.parquet')
ORDER BY viviendas DESC, codigo_postal
LIMIT 15;
