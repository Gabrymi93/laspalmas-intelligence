-- Perfil estacional mensual (promedio 2019-2026).
-- Replica sql/046_vivienda_vacacional_estacionalidad.sql.

WITH mensual AS (
    SELECT
        month,
        avg(CASE WHEN medida_code = 'VIVIENDAS_VACACIONALES_DISPONIBLES' THEN valor END) AS viviendas_disp,
        avg(CASE WHEN medida_code = 'TASA_VIVIENDA_RESERVADA' THEN valor END) AS tasa_reserva,
        avg(CASE WHEN medida_code = 'INGRESOS_TOTALES' THEN valor END) AS ingresos
    FROM clean_input
    WHERE intervalo_code = '_T'
    GROUP BY month
)
SELECT
    month,
    CASE month
        WHEN 1 THEN 'Ene' WHEN 2 THEN 'Feb' WHEN 3 THEN 'Mar'
        WHEN 4 THEN 'Abr' WHEN 5 THEN 'May' WHEN 6 THEN 'Jun'
        WHEN 7 THEN 'Jul' WHEN 8 THEN 'Ago' WHEN 9 THEN 'Sep'
        WHEN 10 THEN 'Oct' WHEN 11 THEN 'Nov' WHEN 12 THEN 'Dic'
    END AS mes_label,
    round(avg(viviendas_disp)) AS viviendas_media,
    round(avg(tasa_reserva), 1) AS reserva_media,
    round(avg(ingresos), 0) AS ingresos_media
FROM mensual
GROUP BY month
ORDER BY month
