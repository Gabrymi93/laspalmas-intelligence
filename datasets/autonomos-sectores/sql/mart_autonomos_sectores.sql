-- Media anual por sector y peso sobre el total de autonomos del ano.
-- Sustituye la logica de sql/029_autonomos_sectores.sql.

WITH anual AS (
    SELECT
        year,
        sector_code,
        sector,
        avg(valor) AS media_anual,
        count(*) AS observaciones
    FROM clean_input
    WHERE valor IS NOT NULL
    GROUP BY year, sector_code, sector
),
total AS (
    SELECT
        year,
        sum(media_anual) AS total_autonomos
    FROM anual
    GROUP BY year
)
SELECT
    a.year,
    a.sector_code,
    a.sector,
    round(a.media_anual, 0) AS media_anual,
    round(a.media_anual * 100.0 / NULLIF(t.total_autonomos, 0), 1) AS pct_sobre_total,
    round(t.total_autonomos, 0) AS total_autonomos,
    a.observaciones
FROM anual a
JOIN total t USING (year)
ORDER BY a.year, a.sector_code
