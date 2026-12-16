-- Total de empresas por ano (estrato total).
-- La media usa las observaciones disponibles del ano (anual/trimestral/mensual).

SELECT
    year,
    round(avg(valor), 0) AS total_empresas,
    count(*) AS observaciones
FROM clean_input
WHERE
    estrato_code = '_T'
    AND valor IS NOT NULL
GROUP BY year
ORDER BY year
