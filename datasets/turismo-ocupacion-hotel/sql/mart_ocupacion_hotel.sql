-- Media anual de ocupacion por habitacion y categoria.
-- Reproduce la logica de ingest/fetch_tourism.py (mean por ano y categoria),
-- pero conservando todas las categorias de la fuente.

SELECT
    year,
    categoria,
    categoria_code,
    avg(valor) AS ocupacion_pct,
    count(*) AS observaciones
FROM clean_input
WHERE valor IS NOT NULL
GROUP BY year, categoria, categoria_code
ORDER BY year, categoria_code
