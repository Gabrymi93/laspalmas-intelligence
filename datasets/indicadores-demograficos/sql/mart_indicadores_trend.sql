-- Vista analitica: indicadores clave por ano para Las Palmas de Gran Canaria.
-- El resto de columnas queda disponible en clean_input para analisis ad hoc.

SELECT
    year,
    date,
    poblacion,
    poblacion_edad_media,
    poblacion_hombres,
    poblacion_mujeres,
    poblacion_extranjera,
    poblacion_extranjera_pc,
    poblacion_00a14,
    poblacion_15a64,
    poblacion_65mas,
    poblacion_00a14_pc,
    poblacion_15a64_pc,
    poblacion_65mas_pc,
    poblacion_indice_dependencia,
    poblacion_indice_dependencia_mayores,
    poblacion_indice_dependencia_menores,
    poblacion_indice_vejez,
    poblacion_indice_juventud,
    poblacion_indice_sobreenvejecimiento,
    poblacion_indice_ancianidad,
    superficie,
    poblacion_ds
FROM clean_input
ORDER BY year
