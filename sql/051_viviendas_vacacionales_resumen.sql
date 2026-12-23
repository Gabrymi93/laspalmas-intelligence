-- Resumen del Registro General Turistico de Canarias para Las Palmas de Gran Canaria
-- Snapshot 2026-12-23. Viviendas unicas tras deduplicar establecimiento_id.
SELECT
    viviendas,
    plazas,
    con_coordenadas,
    coord_en_gran_canaria,
    pct_con_coordenadas
FROM read_parquet('artifacts/mart/registro-viviendas-vacacionales/2026/mart_viviendas_vacacionales_resumen.parquet');
