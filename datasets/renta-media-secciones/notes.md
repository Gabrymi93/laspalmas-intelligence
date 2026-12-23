# Notas — renta-media-secciones

## Quirks de la fuente

- El cubo no tiene columna temporal: `year` se inyecta desde la fuente.
- `TERRITORIO_CODE` para secciones tiene formato `20240101_35016_D01_S001`;
  la sección se extrae con regex a `D01_S001`. El código de municipio (`35016`)
  no contiene guiones bajos y queda excluido por el filtro `_35016_`.
- Los valores están en euros por año (sin multiplicador).

## Validaciones

- PK `(year, seccion_code, medida_code)`.
- `min_rows: 1600` (actual: 1.668 filas clean; 278 secciones × 6 medidas).
- Mart: 278 secciones.
- Cobertura: 2023.
