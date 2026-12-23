-- clean.sql — viviendas vacacionales inscritas en el Registro General Turistico de Canarias
-- Se filtra el municipio de Las Palmas de Gran Canaria.
-- El registro contiene algunos establecimiento_id duplicados (7 grupos, 8 filas
-- extra al 2026-12-23): se conserva una sola fila por ID priorizando coordenadas
-- validas, plazas y direccion. No se conserva el nombre comercial.

WITH lpgc AS (
    SELECT
        normalize_string(establecimiento_id) AS establecimiento_id,
        normalize_string(modalidad) AS modalidad,
        normalize_string(tipologia) AS tipologia,
        normalize_string(clasificacion) AS clasificacion,
        normalize_string(direccion) AS direccion,
        normalize_string(municipio) AS municipio,
        NULLIF(NULLIF(normalize_string(localidad), '_U'), '') AS localidad,
        CASE
            WHEN regexp_matches(trim(normalize_string(codigo_postal)), '^[0-9]{5}$')
            THEN trim(normalize_string(codigo_postal))
        END AS codigo_postal,
        cast_int(dormitorios_individuales) AS dormitorios_individuales,
        cast_int(dormitorios_dobles) AS dormitorios_dobles,
        cast_int(plazas) AS plazas,
        cast_double(longitud) AS longitud,
        cast_double(latitud) AS latitud,
        (
            cast_double(latitud) IS NOT NULL
            AND cast_double(longitud) IS NOT NULL
            AND cast_double(latitud) <> 0
            AND cast_double(longitud) <> 0
        ) AS tiene_coordenadas,
        (
            cast_double(latitud) BETWEEN 27.6 AND 28.3
            AND cast_double(longitud) BETWEEN -16.0 AND -15.2
        ) AS coord_en_gran_canaria
    FROM raw_input
    WHERE upper(trim(municipio)) = 'LAS PALMAS DE GRAN CANARIA'
),
dedupe AS (
    SELECT
        *,
        row_number() OVER (
            PARTITION BY establecimiento_id
            ORDER BY
                tiene_coordenadas DESC,
                coord_en_gran_canaria DESC,
                plazas DESC,
                codigo_postal IS NOT NULL DESC,
                direccion
        ) AS rn
    FROM lpgc
)
SELECT
    establecimiento_id,
    modalidad,
    tipologia,
    clasificacion,
    direccion,
    municipio,
    localidad,
    codigo_postal,
    dormitorios_individuales,
    dormitorios_dobles,
    plazas,
    longitud,
    latitud,
    tiene_coordenadas,
    coord_en_gran_canaria
FROM dedupe
WHERE rn = 1
