-- Serie mensual de viviendas vacacionales (intervalo total).
-- Pivota las 6 medidas; replica sql/045_vivienda_vacacional_trend.sql.

SELECT
    year,
    month,
    round(avg(CASE WHEN medida_code = 'VIVIENDAS_VACACIONALES_DISPONIBLES' THEN valor END)) AS viviendas_disp,
    round(avg(CASE WHEN medida_code = 'VIVIENDAS_VACACIONALES_RESERVADAS' THEN valor END)) AS viviendas_reserv,
    round(avg(CASE WHEN medida_code = 'PLAZAS_DISPONIBLES' THEN valor END)) AS plazas_disp,
    round(avg(CASE WHEN medida_code = 'ESTANCIA_MEDIA_VIVIENDA_VACACIONAL' THEN valor END), 2) AS estancia_media,
    round(avg(CASE WHEN medida_code = 'INGRESOS_TOTALES' THEN valor END), 0) AS ingresos,
    round(avg(CASE WHEN medida_code = 'TASA_VIVIENDA_RESERVADA' THEN valor END), 1) AS tasa_reserva
FROM clean_input
WHERE intervalo_code = '_T'
GROUP BY year, month
ORDER BY year, month
