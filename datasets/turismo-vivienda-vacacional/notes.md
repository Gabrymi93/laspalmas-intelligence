# Notas — turismo-vivienda-vacacional

## Quirks de la fuente

- El TSV contiene todos los municipios de Canarias; se filtra a 35016 en CLEAN.
- En LPGC el unico intervalo de plazas es `_T` (total); el CLEAN conserva el
  intervalo por si la fuente agrega desagregaciones.
- `TIME_PERIOD_CODE` es mensual (`2019-M01`); `year` y `month` se derivan.
- La version 1.32 revisa los valores de 2026-M05 y 2026-M06 respecto a 1.27
  (el resto de meses coincide).
- No hay valores nulos en la serie filtrada.

## Validaciones

- PK `(periodo_code, intervalo_code, medida_code)`.
- `min_rows: 500` (actual: 564; ultimo periodo 2026-M10).
- `time_coverage: 2019-2026`.
