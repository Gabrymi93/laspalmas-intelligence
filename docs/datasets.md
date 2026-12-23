# Cobertura de datos

| Dominio | Dataset | Registros | Período | Granularidad | Fuente |
|---------|---------|-----------|---------|-------------|--------|
| Población | Serie histórica | 114 | 1986-2025 | municipio | ISTAC |
| Demografía | Indicadores | 15 | 2008-2022 | municipio | ISTAC |
| Población | Por sección censal (edad, sexo, origen) | 275 | 2022 | sección | WFS ISTAC |
| Empleo | Paro por sexo/edad | 7.260 | 2008-03 → 2026-06 | municipio, mensual | ISTAC |
| Empleo | Paro por sexo/ocupación | 6.105 | 2011-02 → 2026-06 | municipio, mensual | ISTAC |
| Transporte | GTFS rutas | 46 | 2026 | línea | Guaguas Municipales |
| Transporte | GTFS viajes | 7.009 | 2026 | viaje | Guaguas Municipales |
| Transporte | GTFS horarios | 153.351 | 2026 | parada/viaje | Guaguas Municipales |
| Transporte | GTFS calendario | 9 | 2015-2035 | servicio | Guaguas Municipales |
| Transporte | GTFS paradas | 845 | 2026 | parada | Guaguas Municipales |
| Transporte | Sitycleta bike stations | 11 | 2018 | estación | Ayto LPGC |
| Turismo | Ocupación hotelera | 45 | 2009-2023 | LPGC + categoría | ISTAC |
| Turismo | Pernoctaciones | 197 | 2010-2026 | Gran Canaria, mensual | ISTAC |
| Turismo | Gasto turístico | 96 | 2010-2017 | Canarias, por país | ISTAC |
| Turismo | Vivienda vacacional | 540 | 2019-2026 | LPGC, mensual | ISTAC |
| Economía | Renta bruta por municipio | 45 | 2015-2023 | LPGC por fuente | ISTAC |
| Economía | Renta bruta por sección censal | 12.395 | 2015-2023 | 281 secciones LPGC | ISTAC |
| Economía | Renta media y mediana por sección censal | 278 | 2023 | 278 secciones LPGC | ISTAC |
| Vivienda | Alquiler SERPAVI por sección censal | 7.528 (mart) | 2011-2024 | sección × año × tipo | MIVAU |
| Vivienda | Compraventas residenciales (Las Palmas, Canarias, España) | 234 | 2007-2026-T2 | trimestre × ámbito | Registradores |
| Vivienda | Viviendas vacacionales registradas | 4.735 | corte 2026-12-23 | establecimiento | Gob. Canarias |
| Economía | Empresas por estrato asalariados | 605 | 2012-2026 | LPGC, mensual | ISTAC |
| Economía | Autónomos (cuenta propia) | 114 | 2011-2026 | LPGC, trimestral | ISTAC |
| Seguridad | Atestados accidentes | 76.178 | 1998-2016 | LPGC, calle | Ayto LPGC |
| Seguridad | Atestados heridos | 45.488 | 1998-2016 | LPGC, edad/sexo/gravedad | Ayto LPGC |
| Seguridad | Atestados vehículos | 148.650 | 1998-2016 | LPGC, marca/modelo | Ayto LPGC |
| Urbanismo | PGO Plan General | 6.608 | 2012 | polígono (ZUSO) | SITCAN |
| Urbanismo | PGO catalogación | 821 | 2012 | elemento protegido | SITCAN |
| Urbanismo | Planes parciales | 28 planes GIS | 1994-2024 | polígono (ZUSO) | SITCAN |
| Geografía | Distritos (geometría + indicadores) | 5 | 2022 | distrito | WFS ISTAC |
| Geografía | Barrios (geometría + indicadores) | 121 | 2024 | barrio | WFS ISTAC |
| Geografía | Secciones censales (geometría) | 275 | 2022 | sección | WFS ISTAC |
| Geografía | Callejero municipal | 5.305 | 2026 | segmento vial | Ayto LPGC |
| Ambiente | Calidad aire: sensores propios (mercados) | 7.725 | 2026-05 → 2026-07 | sensor, ~horario | Ayto LPGC |
| Ambiente | Calidad aire: estaciones Gob. de Canarias | 118.840 | 2025-07 → 2026-05 | estación × parámetro | Ayto LPGC |
| Ambiente | Ubicación estaciones calidad del aire | 4 | 2026 | estación (lat/lon) | Ayto LPGC |

**Total**: 36 filas de cobertura (32 datasets en el catálogo), ~630K registros.

> Nota: los valores numéricos son lecturas crudas del sensor (sin factor de escala, pueden incluir negativos).
>
> Nota VV: `parquet/vivienda/viviendas_vacacionales_geocodificadas.parquet` es un enriquecimiento derivado del registro VV (coordenadas del registro + geocodificación CartoCiudad) usado por las consultas de presión habitacional y por la página `Vivienda`.
