# Notas — autonomos-sectores

## Quirks de la fuente

- El CSV contiene todos los municipios de Canarias; el filtro a 35016 se hace
  en CLEAN para conservar el RAW completo.
- Se excluye la actividad `_T` (total) porque el total ya vive en el dataset
  `autonomos`.
- El sector `_U` ("Dato desconocido") se conserva: es informacion de la fuente.
- `ESTADO_OBSERVACION`, `CONFIDENCIALIDAD_OBSERVACION` y `NOTAS_OBSERVACION`
  se conservan como texto aunque esten vacias.

## Validaciones

- PK `(periodo_code, sector_code)`.
- `min_rows: 2300` (actual: 2398).
- `time_coverage: 2010-2025`.
