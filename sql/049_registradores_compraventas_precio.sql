-- Precio medio declarado de compraventa residencial (€/m2): Las Palmas vs Canarias vs Espana
-- Fuente: Colegio de Registradores (open data). Ultimos ocho trimestres disponibles.
WITH d AS (
    SELECT *
    FROM read_parquet('artifacts/mart/registradores-compraventas/2026/mart_compraventas_residencial.parquet')
)
SELECT
    year,
    quarter,
    periodo,
    max(CASE WHEN ambito = 'provincia' THEN viviendas_precio_m2 END) AS las_palmas_eur_m2,
    max(CASE WHEN ambito = 'comunidad' THEN viviendas_precio_m2 END) AS canarias_eur_m2,
    max(CASE WHEN ambito = 'nacional' THEN viviendas_precio_m2 END) AS espana_eur_m2
FROM d
WHERE
    year > 2024
    OR (year = 2024 AND quarter >= 3)
GROUP BY year, quarter, periodo
ORDER BY year, quarter;
