# Notas — turismo-ocupacion-hotel

## Quirks de la fuente

- El CSV contiene todos los municipios de Canarias y 5 medidas; se filtra a
  35016 y a `TASA_OCUPACION_HABITACION` en CLEAN.
- 2009 aparece como periodo anual (`2009`) y el resto como mensual
  (`2009-M01`...). El MART agrupa por ano y categoria; la observacion anual,
  si tiene valor, entra en la media igual que en el script legacy.
- La fuente 1.73 trae 231 periodos (`2009` anual + mensuales hasta 2026-M10) y
  1.848 filas para LPGC. Hay 1.167 valores nulos (categorias individuales); se
  conservan en CLEAN y se excluyen del MART.
  Respecto a 1.16 los valores 2009-2022 cambian ligeramente (redondeo/revision)
  y 2023 se completa con los 12 meses (media 75,0% frente al 82,7% anual previo).
- La fuente tiene 8 categorias; las individuales (1-5 estrellas) son todas
  nulas en esta serie. El MART contiene las 3 agregadas (`ESTRELLAS_S1`,
  `ESTRELLAS_S2`, `_T`) con media anual, 54 filas en 2009-2026.
- El CSV 1.73 necesita `quote: '"'` explicito en `clean.read`: con la
  autodeteccion de DuckDB falla el parseo de `"1, 2 y 3 Estrellas"`.
- `ESTADO_OBSERVACION` y `CONFIDENCIALIDAD_OBSERVACION` se conservan como
  columnas de texto.

## Validaciones

- PK `(periodo_code, categoria_code, medida_code)`.
- `min_rows: 1400` (actual: 1848).
- `time_coverage: 2009-2026`.
