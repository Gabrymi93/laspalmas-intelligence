-- Evolucion anual de accidentes y victimas.

SELECT
    year,
    count(*) AS accidentes,
    sum(vehiculos) AS vehiculos,
    sum(heridos) AS heridos,
    sum(denuncias) AS denuncias,
    round(avg(heridos), 2) AS media_heridos
FROM clean_input
GROUP BY year
ORDER BY year
