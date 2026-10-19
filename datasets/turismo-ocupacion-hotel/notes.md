# Notas — turismo-ocupacion-hotel

## Quirks de la fuente

- El CSV contiene todos los municipios de Canarias y 5 medidas; se filtra a
  35016 y a `TASA_OCUPACION_HABITACION` en CLEAN.
- 2009 aparece como periodo anual (`2009`) y el resto como mensual
  (`2009-M01`...). El MART agrupa por ano y categoria; la observacion anual,
  si tiene valor, entra en la media igual que en el script legacy.
- Hay 927 valores nulos en la serie del municipio (principalmente categorias
  individuales). Se conservan en CLEAN y se excluyen del MART.
- El parquet legacy tenia solo 3 categorias agregadas (`1, 2 y 3 Estrellas`,
  `4 y 5 Estrellas`, `Total`). La fuente actual tiene 8 categorias, pero las
  individuales (1-5 estrellas) solo tienen nulos en esta serie; el MART
  contiene las 3 agregadas y mantiene paridad con el legacy.
- `ESTADO_OBSERVACION` y `CONFIDENCIALIDAD_OBSERVACION` se conservan como
  columnas de texto.

## Validaciones

- PK `(periodo_code, categoria_code, medida_code)`.
- `min_rows: 1400` (actual: 1464).
- `time_coverage: 2009-2023`.
