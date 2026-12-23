# registradores-compraventas

Compraventas de inmuebles de uso residencial en **Las Palmas (provincia)**,
**Canarias** y **España**, serie trimestral del Colegio de Registradores.

## Fuente

- Colegio de Registradores, portal de datos abiertos (licencia ODbL 1.0):
  `https://opendata.registradores.org/dataset/dataset/compraventas-de-inmuebles-uso-residencial-por-provincia`
- Descarga directa: `RP_ComprvResid_2007-2t2026.csv`
- Granularidad: trimestre × ámbito (provincia / comunidad / nacional)
- Campos: número de operaciones (`viviendas_num`), **importe medio por operación** (`viviendas_importe_medio`, €) y precio medio €/m²; garajes y trasteros.

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original (separador `;`, decimal con coma) |
| CLEAN | tres ámbitos filtrados, tipos normalizados |
| MART | `mart_compraventas_residencial` (una fila por trimestre y ámbito) |

## Ejecución

```bash
make run/registradores-compraventas
make publish
```

## Notas

- Es precio declarado en escritura, no precio de oferta.
- No tiene detalle municipal ni de barrio: sirve como benchmark provincial,
  autonómico y nacional.
- **Atención (semántica temporal)**: la ficha oficial habla de compraventas
  trimestrales y de importe medio por operación. En los datos, `viviendas_num`
  coincide con el dato de "últimos doce meses" del informe ERI (698.684
  compraventas en España en 2026-T2), por lo que parece un acumulado móvil de
  doce meses más que un flujo trimestral; confirmar con la fuente antes de
  compararlo con flujos trimestrales. `viviendas_importe_medio` es el importe
  medio por operación (€), no un total; su periodo exacto también está por
  confirmar.
