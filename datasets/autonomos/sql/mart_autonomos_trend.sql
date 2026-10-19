-- Serie anual de autonomos (media de las observaciones disponibles del ano).
-- Sustituye la logica de dashboard/utils/queries.py (autonomos_trend).

SELECT
    year,
    round(avg(valor), 0) AS autonomos,
    count(*) AS observaciones
FROM clean_input
WHERE valor IS NOT NULL
GROUP BY year
ORDER BY year
