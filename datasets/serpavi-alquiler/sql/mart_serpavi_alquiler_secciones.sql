-- Alquiler SERPAVI por seccion censal, ano y tipo de vivienda (VC = colectiva, VU = unifamiliar).
-- Pivota las metricas del cubo ancho a columnas.

SELECT
    year,
    seccion_code,
    distrito_code,
    max(cusec) AS cusec,
    tipo_vivienda,
    max(CASE WHEN metrica = 'BI_ALVHEPCO' THEN valor END) AS n_testigos,
    round(max(CASE WHEN metrica = 'ALQM2_LV_M' THEN valor END), 2) AS alquiler_m2_med,
    round(max(CASE WHEN metrica = 'ALQM2_LV_25' THEN valor END), 2) AS alquiler_m2_p25,
    round(max(CASE WHEN metrica = 'ALQM2_LV_75' THEN valor END), 2) AS alquiler_m2_p75,
    round(max(CASE WHEN metrica = 'ALQTBID12_M' THEN valor END), 0) AS alquiler_mes_med,
    round(max(CASE WHEN metrica = 'ALQTBID12_25' THEN valor END), 0) AS alquiler_mes_p25,
    round(max(CASE WHEN metrica = 'ALQTBID12_75' THEN valor END), 0) AS alquiler_mes_p75,
    round(max(CASE WHEN metrica = 'SLVM2_M' THEN valor END), 0) AS superficie_med,
    round(max(CASE WHEN metrica = 'SLVM2_25' THEN valor END), 0) AS superficie_p25,
    round(max(CASE WHEN metrica = 'SLVM2_75' THEN valor END), 0) AS superficie_p75
FROM clean_input
GROUP BY year, seccion_code, distrito_code, tipo_vivienda
ORDER BY year, seccion_code, tipo_vivienda
