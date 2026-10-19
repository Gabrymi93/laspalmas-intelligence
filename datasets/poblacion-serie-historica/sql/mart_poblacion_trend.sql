-- Vista analitica: una fila por ano, medidas principales en columnas.
-- Sustituye la logica que hoy vive en dashboard/utils/queries.py y sql/001.

SELECT
    year,
    max(CASE WHEN measure_code = 'POBLACION' THEN value END) AS poblacion,
    max(CASE WHEN measure_code = 'POBLACION_VA' THEN value END) AS variacion_anual,
    max(CASE WHEN measure_code = 'POBLACION_TVA' THEN value END) AS tasa_variacion_anual
FROM clean_input
GROUP BY year
ORDER BY year
