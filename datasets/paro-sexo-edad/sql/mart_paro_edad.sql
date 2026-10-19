-- Paro medio anual por grupo de edad (sexo total).
-- Sustituye la logica de dashboard/utils/queries.py (paro_por_edad_anios).

SELECT
    year,
    edad_code,
    edad,
    round(avg(paro), 0) AS paro_medio,
    min(paro) AS paro_min,
    max(paro) AS paro_max,
    count(*) AS meses
FROM clean_input
WHERE
    sexo_code = '_T'
    AND edad_code != '_T'
GROUP BY year, edad_code, edad
ORDER BY year, edad_code
