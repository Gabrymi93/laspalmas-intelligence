# Notas — serpavi-alquiler

## Quirks de la fuente

- Workbook Excel de 68 MB; la lectura se hace solo de la hoja
  `Secciones censales` y requiere `openpyxl`.
- Formato **ancho**: 285 columnas = 5 claves + 20 métricas × 14 años
  (`_11` … `_24`, interpretados como 2011–2024).
- Los códigos de métrica tienen patrones distintos: `BI_ALVHEPCO_TVC_11`
  (con `T`) mientras las demás usan `_VC_11`. Regex usada:
  `^(.+)_T?(VC|VU)_(\d{2})$`.
- `CUSEC` es un código de 10 cifras: `CPRO(2)+CUMUN(3)+CUDIS(2)+SECCION(3)`.
  De ahí `seccion_code = D{distrito}_S{seccion}` (p. ej. `3501601001` → `D01_S001`),
  alineado con `parquet/geografia/dim_hierarchy.parquet`.
- Las celdas vacías se descartan en CLEAN (41.341 filas largas de 273
  secciones; 271 secciones con al menos un dato).
- CLEAN conserva `litmun` y `cumun` como metadatos de control.

## Semántica

- `BI_ALVHEPCO_*` → número de testigos (contratos de alquiler observados).
- `ALQM2_LV_*` → alquiler €/m²/mes (M, 25, 75).
- `ALQTBID12_*` → alquiler mensual € (M, 25, 75).
- `SLVM2_*` → superficie m² (M, 25, 75).
- `VC` = vivienda colectiva; `VU` = vivienda unifamiliar.

## Validaciones

- PK `(year, seccion_code, metrica, tipo_vivienda)`.
- `min_rows: 35000` (actual: 41.341).
- Mart: 7.528 filas (3.764 VC + 3.764 VU; 271 secciones × 14 años × 2 tipos).
- Cuadratura 2023 VC: suma de testigos = 20.438 (dato municipal oficial).
