-- Gasto turistico anual por pais de residencia.

SELECT
    year,
    paese,
    paese_code,
    sum(valor) AS spesa
FROM clean_input
WHERE valor IS NOT NULL
GROUP BY year, paese, paese_code
ORDER BY year, spesa DESC
