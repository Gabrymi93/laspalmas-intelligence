-- Renta por seccion censal, una fila por ano y seccion.
-- Vista preparada para el join territorial con distritos/barrios.

SELECT
    year,
    seccion_code,
    max(CASE WHEN medida_code = 'SUELDOS_SALARIOS' THEN valor END) AS sueldos,
    max(CASE WHEN medida_code = 'PENSIONES' THEN valor END) AS pensiones,
    max(CASE WHEN medida_code = 'PRESTACIONES_DESEMPLEO' THEN valor END) AS prest_desempleo,
    max(CASE WHEN medida_code = 'OTRAS_PRESTACIONES' THEN valor END) AS otras_prestaciones,
    max(CASE WHEN medida_code = 'OTROS_INGRESOS' THEN valor END) AS otros_ingresos
FROM clean_input
GROUP BY year, seccion_code
ORDER BY year, seccion_code
