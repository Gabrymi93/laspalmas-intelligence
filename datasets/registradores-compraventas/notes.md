# Notas — registradores-compraventas

## Quirks de la fuente

- CSV con BOM, separador `;`, decimales con coma y una columna vacía final.
  Se lee con `columns` en `VARCHAR` y se convierte con `normalize_italian_number`.
- `geo` distingue `Nacional`, `Comunidad` y `Provincia`; `cod-ca=5` es
  Canarias y `cod-prv=35` es Las Palmas.
- **Semántica temporal**: aunque el archivo se describe como trimestral, los
  valores de `viv-num`/`viv-imp` parecen acumulados de los últimos doce meses
  (coinciden con los "últimos doce meses" de la Estadística Registral
  Inmobiliaria). Mantener la precaución al comparar con INE u otras fuentes
  trimestrales.
- `viv-imp` se conserva tal cual; no se usa para derivar precios medios sin
  verificar unidad y periodo.

## Validaciones

- PK `(year, quarter, ambito)`.
- `min_rows: 200` (actual: 234 filas clean: 78 trimestres × 3 ámbitos).
- Cobertura: 2007-T1 → 2026-T2; 2026 parcial.
