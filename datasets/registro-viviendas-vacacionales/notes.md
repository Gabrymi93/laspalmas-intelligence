# Notas — registro-viviendas-vacacionales

## Quirks de la fuente

- CSV con separador `;`, 16 columnas; se lee por posición con `columns` para
  aislar acentos, comas y campos sucios.
- `localidad` usa `_U` para "desconocido"; se convierte en NULL.
- `codigo_postal` solo se conserva si tiene 5 cifras; los demás van a `NULL`
  (en el MART se agrupan como `SIN_CP`).
- Coordenadas: `tiene_coordenadas` = lat/lon no nulas y distintas de 0;
  `coord_en_gran_canaria` = bounding box aproximado del sur de Gran Canaria.
- Al 2026-12-23: 4.735 viviendas únicas y 19.678 plazas en LPGC (4.743 filas
  originales, 8 duplicados de ID eliminados); 1.629 sin coordenadas válidas.
  Hay registros con municipio LPGC y CP/coordenadas de otras islas: el flag
  `coord_en_gran_canaria` ayuda a detectarlos.

## Validaciones

- PK `establecimiento_id`.
- `min_rows: 4500` (actual: 4.735 filas).
- Mart por CP: 79 grupos (incluido `SIN_CP`).
- Corte: 2026-12-23.
