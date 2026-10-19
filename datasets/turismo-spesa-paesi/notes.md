# Notas — turismo-spesa-paesi

## Quirks de la fuente

- La fuente tiene 15 medidas (gasto, gasto en destino/origen, tasas de
  variacion); se filtra a `GASTO` en CLEAN.
- Los periodos mezclan anuales (`2010`) y trimestrales (`2017-Q4`). El legacy
  usaba solo los anuales (`length = 4`); se replica ese corte.
- `TERRITORIO_CODE` es `ES70` (texto), no un codigo numerico.
- No hay valores nulos en la serie filtrada.

## Validaciones

- PK `(periodo_code, paese_code, medida_code)`.
- `min_rows: 400` (actual: 480).
- `time_coverage: 2010-2017`.
