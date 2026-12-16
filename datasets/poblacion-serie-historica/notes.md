# Notas — poblacion-serie-historica

## Quirks de la fuente

- `TIME_PERIOD_CODE` y `TIME_PERIOD#es` coinciden; se usa el `_CODE`.
- `OBS_VALUE` puede ser nulo (p. ej. `POBLACION_VA` en 1986). No se imputa.
- `CONFIDENCIALIDAD_OBSERVACION#es` y `NOTAS_OBSERVACION#es` son 100% nulas
  para el municipio 35016 (0/117 filas con valor). Se descartan en `clean.sql`;
  no se pierde informacion.
- `ESTADO_OBSERVACION_CODE = 'M'` aparece en 6 filas y significa dato no
  disponible; se conserva para que el consumidor pueda distinguirlo de un
  valor realmente nulo. El parquet legacy **no** tenia esta columna: la nueva
  capa clean preserva mas informacion que la anterior.
- El parquet legacy conservaba una columna `notes` proveniente de
  `NOTAS_OBSERVACION#es`, pero estaba vacia en las 114 filas del legacy.
- El CSV completo contiene todas las islas y municipios de Canarias (11.058
  filas); el filtro a 35016 se hace en CLEAN, no en RAW, para conservar el
  original auditable.

## Validaciones

- PK `(year, measure_code)`.
- `min_rows: 100` (actual: 117).
- `time_coverage: 1986-2026`.
