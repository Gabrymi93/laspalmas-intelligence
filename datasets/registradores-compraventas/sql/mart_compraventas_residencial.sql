-- Serie trimestral de compraventas residenciales por ambito.
-- Los valores se mantienen tal como los publica la fuente.
-- Ver notes.md: la ficha oficial describe la serie como trimestral y el importe
-- como medio por operacion; en los datos viv-num parece acumulado movil de doce
-- meses. No comparar directamente con flujos trimestrales INE.

SELECT
    year,
    quarter,
    printf('%04d-Q%d', year, quarter) AS periodo,
    ambito,
    cod_ca,
    ca,
    cod_prv,
    prv,
    viviendas_num,
    viviendas_importe_medio,
    viviendas_precio_m2,
    garajes_num,
    garajes_importe_medio,
    garajes_precio_m2,
    trasteros_num,
    trasteros_importe_medio,
    trasteros_precio_m2
FROM clean_input
ORDER BY ambito, year, quarter
