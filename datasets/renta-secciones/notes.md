# Notas — renta-secciones

## Quirks de la fuente

- Un cubo por ano; los cubos no tienen columna temporal. `year` se inyecta
  desde la fuente (`inject_column`).
- `TERRITORIO_CODE` tiene formato `20160101_35016_D01_S001`; la seccion se
  extrae con regex a `D01_S001`.
- Los cubos antiguos no tienen `CONFIDENCIALIDAD_OBSERVACION_CODE`,
  `UNIDAD_MEDIDA` ni `MULTIPLICADOR_UNIDAD`; el union por nombre las deja NULL.
- Los datos son porcentajes de composicion de la renta.

## Validaciones

- PK `(year, seccion_code, medida_code)`.
- `min_rows: 12000` (actual: 12.395).
- `time_coverage: 2015-2023`.
