# Notas — autonomos

## Quirks de la fuente

- Las dos fuentes tienen esquemas distintos: E58015B usa
  `LUGAR_COTIZACION_CODE` y C00069A usa `TERRITORIO_CODE`. El toolkit las une
  por nombre (`clean.read.mode: all`), dejando NULL las columnas ausentes.
- `fuente` se deriva de la columna presente; no se inventa una fuente cuando
  ambas estan presentes.
- `TIME_PERIOD_CODE` es mensual (`2010-M03`) en E58015B y trimestral
  (`2025-Q1`) en C00069A. `month` y `quarter` se derivan por separado.
- Se replica el corte legacy: E58015B hasta 2025, C00069A desde 2025. En 2025
  conviven 12 observaciones mensuales y 4 trimestrales; la media anual del
  MART usa todas y `observaciones` lo hace visible. C00069A aporta tambien
  2026-Q2 y 2026-Q3 (ultimo dato: 2026-Q3).
- `ESTADO_OBSERVACION`, `CONFIDENCIALIDAD_OBSERVACION` y `NOTAS_OBSERVACION`
  se conservan como texto aunque esten vacias.

## Validaciones

- PK `(periodo_code, tipo)`.
- `min_rows: 110` (actual: 116).
- `time_coverage: 2010-2026`.
