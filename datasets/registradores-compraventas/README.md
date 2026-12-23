# registradores-compraventas

Compraventas de inmuebles de uso residencial en **Las Palmas (provincia)**,
**Canarias** y **España**, serie trimestral del Colegio de Registradores.

## Fuente

- Colegio de Registradores, portal de datos abiertos (licencia ODbL 1.0):
  `https://opendata.registradores.org/dataset/dataset/compraventas-de-inmuebles-uso-residencial-por-provincia`
- Descarga directa: `RP_ComprvResid_2007-2t2026.csv`
- Granularidad: trimestre × ámbito (provincia / comunidad / nacional)
- Campos: número de viviendas, importe y precio medio €/m²; garajes y trasteros.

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
- **Atención**: en el CSV los recuentos e importes de cada fila parecen ser
  acumulados móviles de doce meses (p. ej. 698.684 compraventas en 2026-T2
  coincide con "últimos doce meses" del informe ERI). No confundir con flujos
  trimestrales. El precio €/m² se mantiene tal cual la fuente.
