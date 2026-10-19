-- Distribucion por franja horaria (desde 2000, como el analisis legacy).

WITH base AS (
    SELECT
        TRY_CAST(regexp_extract(hora, '(\d{2})', 1) AS INTEGER) AS hora_num,
        heridos
    FROM clean_input
    WHERE year >= 2000 AND hora IS NOT NULL
)
SELECT
    CASE
        WHEN hora_num BETWEEN 0 AND 5 THEN '00-06 madrugada'
        WHEN hora_num BETWEEN 6 AND 11 THEN '06-12 manana'
        WHEN hora_num BETWEEN 12 AND 17 THEN '12-18 tarde'
        WHEN hora_num BETWEEN 18 AND 23 THEN '18-24 noche'
    END AS franja,
    count(*) AS accidentes,
    round(avg(heridos), 2) AS media_heridos
FROM base
WHERE hora_num IS NOT NULL
GROUP BY franja
ORDER BY accidentes DESC
