-- clean.sql — atestados de accidentes (Policia Local LPGC, 1998-2016)
-- `year` viene inyectado por fuente; el resto se normaliza desde el CSV.
-- Encoding UTF-8: corrige la mojibake del pipeline legacy (latin1).
-- `HORA` vacia se convierte en NULL.

SELECT
    cast_bigint(DILIG) AS dilig,
    normalize_string(LUGAR) AS lugar,
    normalize_string(ALTURA_DE) AS altura_de,
    normalize_string(FECHA) AS fecha,
    normalize_string(HORA) AS hora,
    cast_double(VEHICULOS) AS vehiculos,
    cast_double(HERIDOS) AS heridos,
    normalize_string(DESTINO) AS destino,
    replace(normalize_string(COLISION), 'vÝa', 'vía') AS colision,
    replace(
        replace(
            replace(normalize_string(INFR_COND), 'trßfico', 'tráfico'),
            'policÝa',
            'policía'
        ),
        'se±aal',
        'señal'
    ) AS infr_cond,
    normalize_string(INFR_PEAT) AS infr_peat,
    cast_double(DENUNCIAS) AS denuncias,
    cast_int(year) AS year
FROM raw_input
WHERE cast_int(year) IS NOT NULL
