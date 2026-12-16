# Notas — empresas-estrato

## Quirks de la fuente

- La serie mezcla frecuencias: `periodo_code` puede ser anual (`2012`) o con
  mes (`2012-M03`). `year` se deriva siempre; `month` solo existe cuando el
  codigo contiene `-M`.
- El CSV contiene todos los municipios de Canarias; el filtro a 35016 se hace
  en CLEAN para conservar el RAW completo.
- Las etiquetas de estrato del RAW contienen espacios no separables (NBSP);
  se normalizan a espacios normales en `estrato`. `estrato_label` es la
  etiqueta corta usada por dashboard y SQL.
- `ESTADO_OBSERVACION`, `CONFIDENCIALIDAD_OBSERVACION` y `NOTAS_OBSERVACION`
  estan vacias en todas las filas del municipio, pero se conservan como
  columnas de texto.
- `OBS_VALUE` no tiene nulos en la serie del municipio.
- La media anual incluye la observacion anual y las mensuales/trimestrales del
  mismo ano (mismo comportamiento que `sql/019_empresas_evolucion.sql`). La
  columna `observaciones` del MART hace visible cuantas observaciones entran
  en la media; no se cambia el calculo para no romper la paridad legacy.

## Validaciones

- PK `(periodo_code, estrato_code, medida_code)`.
- `min_rows: 600` (actual: 630; ultimo periodo 2026-M11).
- `time_coverage: 2012-2026`.
