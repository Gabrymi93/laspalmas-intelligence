# Notas — paro-sexo-edad

## Quirks de la fuente

- `TIME_PERIOD_CODE` tiene formato `YYYY-Mnn` (p. ej. `2008-M03`); `year` y
  `month` se derivan en CLEAN.
- `TIME_PERIOD#es` tiene formato `MM/YYYY` y se conserva como
  `periodo_label`.
- `SEXO_CODE`: `F`, `M`, `_T`. `EDAD_CODE`: `_T`, `Y_LT20`, `Y20T24`,
  `Y25T29`, ..., `Y_GE60`.
- El CSV contiene todos los municipios de Canarias; el filtro a 35016 se hace
  en CLEAN para conservar el RAW completo.
- `ESTADO_OBSERVACION`, `CONFIDENCIALIDAD_OBSERVACION` y `NOTAS_OBSERVACION`
  estan vacias en todas las filas del municipio, pero se conservan como
  columnas de texto para no perder el contrato de la fuente.
- `OBS_VALUE` no tiene nulos en la serie del municipio.

## Validaciones

- PK `(periodo_code, sexo_code, edad_code)`.
- `min_rows: 7000` (actual: 7.425; ultimo periodo 2026-M11).
- `time_coverage: 2008-2026`.
