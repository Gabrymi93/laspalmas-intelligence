# Notas — turismo-spesa-paesi

## Quirks de la fuente

- La fuente tiene 15 medidas (gasto, gasto en destino/origen, tasas de
  variacion); se filtra a `GASTO` en CLEAN.
- Los periodos mezclan anuales (`2010`) y trimestrales (`2017-Q4`). El legacy
  usaba solo los anuales (`length = 4`); se replica ese corte.
- `TERRITORIO_CODE` es `ES70` (texto), no un codigo numerico.
- La fuente 1.3 expresa los valores en miles de euros (metadata UNIT_MULT=3);
  `clean.sql` multiplica por 1000 para mantener el contrato en euros.
- No hay valores nulos en la serie filtrada.

## Validaciones

- PK `(periodo_code, paese_code, medida_code)`.
- `min_rows: 400` (actual: 96).
- `time_coverage: 2010-2017`.
