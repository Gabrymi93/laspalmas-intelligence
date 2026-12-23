-- Serie trimestral de compraventas residenciales por ambito.
-- Los valores se mantienen tal como los publica la fuente.
-- Ver notes.md: en esta fuente los recuentos e importes parecen acumulados
-- moviles de doce meses; no comparar directamente con flujos trimestrales INE.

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
    viviendas_importe,
    viviendas_precio_m2,
    garajes_num,
    garajes_importe,
    garajes_precio_m2,
    trasteros_num,
    trasteros_importe,
    trasteros_precio_m2
FROM clean_input
ORDER BY ambito, year, quarter
