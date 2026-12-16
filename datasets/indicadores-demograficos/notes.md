# Notas — indicadores-demograficos

## Quirks de la fuente

- El CSV contiene todos los municipios de Canarias; el filtro a 35016 se hace
  en CLEAN para conservar el RAW completo.
- La tabla es ancha y estable (45 columnas). No hay pivotes ni agregaciones.
- `date` viene como fecha (`YYYY-01-01`); se conserva y se deriva `year`.
- `geocode` se castea a entero para evitar comparaciones string.
- No se descarta ninguna columna: todas las medidas del ISTAC se preservan en
  CLEAN.

## Validaciones

- PK `(geocode, year)`.
- `min_rows: 15` (2008-2022).
- `not_null`: `year`, `geocode`, `poblacion`.
