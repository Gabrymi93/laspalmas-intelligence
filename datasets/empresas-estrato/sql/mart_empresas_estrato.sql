-- Media anual por estrato y peso sobre el total de empresas del ano.
-- Sustituye la logica de sql/019_empresas_evolucion.sql.

WITH anual AS (
    SELECT
        year,
        estrato_code,
        estrato_label,
        avg(valor) AS media_anual,
        count(*) AS observaciones
    FROM clean_input
    WHERE
        estrato_code != '_T'
        AND valor IS NOT NULL
    GROUP BY year, estrato_code, estrato_label
),
total AS (
    SELECT
        year,
        avg(valor) AS total_empresas
    FROM clean_input
    WHERE
        estrato_code = '_T'
        AND valor IS NOT NULL
    GROUP BY year
)
SELECT
    a.year,
    a.estrato_code,
    a.estrato_label,
    round(a.media_anual, 0) AS media_anual,
    round(a.media_anual * 100.0 / NULLIF(t.total_empresas, 0), 1) AS pct_sobre_total,
    round(t.total_empresas, 0) AS total_empresas,
    a.observaciones
FROM anual a
JOIN total t USING (year)
ORDER BY a.year, a.estrato_code
