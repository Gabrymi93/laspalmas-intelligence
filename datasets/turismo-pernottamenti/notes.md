# Notas — turismo-pernottamenti

## Quirks de la fuente

- La fuente tiene 9 medidas y 8 islas; se filtra a `PERNOCTACIONES` y
  `Gran Canaria` en CLEAN.
- Las dimensiones `ALOJAMIENTO_TURISTICO_TIPO` y `NACIONALIDAD` son `_T` en
  esta serie; el MART suma igualmente para no depender de ese detalle.
- `TIME_PERIOD_CODE` es mensual (`2010-M01`); `year` y `month` se derivan.
- No hay valores nulos en la serie filtrada.

## Validaciones

- PK `(periodo_code, tipo_code, nazionalita_code, medida_code)`.
- `min_rows: 190` (actual: 202; ultimo periodo 2026-M10).
- `time_coverage: 2010-2026`.
