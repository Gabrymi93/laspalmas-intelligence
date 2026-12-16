-- Pernoctaciones mensuales en Gran Canaria.
-- Suma las dimensiones de tipo/nacionalidad (en la fuente son `_T`).

SELECT
    year,
    month,
    sum(valor) AS pernottamenti,
    count(*) AS observaciones
FROM clean_input
WHERE valor IS NOT NULL
GROUP BY year, month
ORDER BY year, month
