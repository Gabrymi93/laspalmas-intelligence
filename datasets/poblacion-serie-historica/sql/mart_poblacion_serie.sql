-- Serie larga pass-through: mantiene todas las medidas y el estado de observacion.

SELECT
    year,
    measure_code,
    measure,
    value,
    estado_observacion,
    estado_observacion_code
FROM clean_input
ORDER BY year, measure_code
