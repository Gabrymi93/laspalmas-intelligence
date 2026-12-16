-- Serie mensual de paro total, hombres y mujeres (grupo de edad total).
-- Sustituye la logica de dashboard/utils/queries.py (paro_mensual_sexo).

SELECT
    periodo_code,
    year,
    month,
    max(CASE WHEN sexo_code = '_T' THEN paro END) AS total,
    max(CASE WHEN sexo_code = 'M' THEN paro END) AS hombres,
    max(CASE WHEN sexo_code = 'F' THEN paro END) AS mujeres
FROM clean_input
WHERE edad_code = '_T'
GROUP BY periodo_code, year, month
ORDER BY year, month
