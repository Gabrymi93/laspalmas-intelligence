-- clean.sql — compraventas de inmuebles de uso residencial (Colegio de Registradores)
-- CSV con separador ';' y decimales con coma. Se conservan tres ambitos:
-- provincia de Las Palmas (35), comunidad de Canarias (5) y total nacional.

SELECT
    cast_int(ano) AS year,
    cast_int(trim) AS quarter,
    lower(normalize_string(geo)) AS ambito,
    normalize_string(cod_ca) AS cod_ca,
    normalize_string(ca) AS ca,
    normalize_string(cod_prv) AS cod_prv,
    normalize_string(prv) AS prv,
    cast_int(viv_num) AS viviendas_num,
    normalize_italian_number(viv_imp) AS viviendas_importe_medio,
    normalize_italian_number(viv_pm2) AS viviendas_precio_m2,
    cast_int(gar_num) AS garajes_num,
    normalize_italian_number(gar_imp) AS garajes_importe_medio,
    normalize_italian_number(gar_pm2) AS garajes_precio_m2,
    cast_int(tras_num) AS trasteros_num,
    normalize_italian_number(tras_imp) AS trasteros_importe_medio,
    normalize_italian_number(tras_pm2) AS trasteros_precio_m2
FROM raw_input
WHERE
    cast_int(ano) IS NOT NULL
    AND cast_int(trim) IS NOT NULL
    AND (
        (lower(normalize_string(geo)) = 'provincia' AND normalize_string(cod_prv) = '35')
        OR (lower(normalize_string(geo)) = 'comunidad' AND normalize_string(cod_ca) = '5')
        OR lower(normalize_string(geo)) = 'nacional'
    )
