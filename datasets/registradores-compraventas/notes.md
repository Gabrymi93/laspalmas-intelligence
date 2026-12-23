# Notas — registradores-compraventas

## Quirks de la fuente

- CSV con BOM, separador `;`, decimales con coma y una columna vacía final.
  Se lee con `columns` en `VARCHAR` y se convierte con `normalize_italian_number`.
- `geo` distingue `Nacional`, `Comunidad` y `Provincia`; `cod-ca=5` es
  Canarias y `cod-prv=35` es Las Palmas.
- **Semántica temporal**: la ficha oficial describe la serie como compraventas
  trimestrales y `viv-imp` como importe medio por operación. Sin embargo,
  `viv-num` (698.684 compraventas en España en 2026-T2) coincide exactamente con
  el dato de "últimos doce meses" de la Estadística Registral Inmobiliaria, por
  lo que parece un acumulado móvil de doce meses. Confirmar con la fuente antes
  de comparar con flujos trimestrales INE.
- `viv-imp` es el **importe medio por operación (€)**, no un importe total; no
  sumarlo ni tratarlo como flujo. Su periodo exacto de cálculo está por confirmar.

## Validaciones

- PK `(year, quarter, ambito)`.
- `min_rows: 200` (actual: 234 filas clean: 78 trimestres × 3 ámbitos).
- Cobertura: 2007-T1 → 2026-T2; 2026 parcial.
