-- Pernoctaciones anuales en Gran Canaria.

SELECT
    year,
    sum(valor) AS pernottamenti
FROM clean_input
WHERE valor IS NOT NULL
GROUP BY year
ORDER BY year
