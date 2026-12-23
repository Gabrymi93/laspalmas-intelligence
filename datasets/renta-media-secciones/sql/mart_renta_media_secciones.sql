-- Renta media y mediana por seccion censal, una fila por ano y seccion.
-- Las seis medidas del cubo ISTAC se pivotan a columnas.

SELECT
    year,
    seccion_code,
    round(max(CASE WHEN medida_code = 'RENTA_NETA_MEDIA_HOGAR' THEN valor END), 0) AS renta_neta_media_hogar,
    round(max(CASE WHEN medida_code = 'RENTA_NETA_MEDIA_PERSONA' THEN valor END), 0) AS renta_neta_media_persona,
    round(max(CASE WHEN medida_code = 'RENTA_NETA_UNIDAD_CONSUMO_MEDIA' THEN valor END), 0) AS renta_neta_uc_media,
    round(max(CASE WHEN medida_code = 'RENTA_NETA_UNIDAD_CONSUMO_MEDIANA' THEN valor END), 0) AS renta_neta_uc_mediana,
    round(max(CASE WHEN medida_code = 'RENTA_BRUTA_MEDIA_HOGAR' THEN valor END), 0) AS renta_bruta_media_hogar,
    round(max(CASE WHEN medida_code = 'RENTA_BRUTA_MEDIA_PERSONA' THEN valor END), 0) AS renta_bruta_media_persona
FROM clean_input
GROUP BY year, seccion_code
ORDER BY year, seccion_code
