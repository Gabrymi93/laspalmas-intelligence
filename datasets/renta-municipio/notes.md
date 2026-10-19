# Notas — renta-municipio

## Quirks de la fuente

- `TIME_PERIOD_CODE` ya es el ano (2015-2023); no hay desagregacion mensual.
- El CSV contiene todos los municipios; se filtra a 35016 en CLEAN.
- Las medidas son porcentajes de composicion de la renta.

## Validaciones

- PK `(year, medida_code)`.
- `min_rows: 40` (actual: 45).
- `time_coverage: 2015-2023`.
