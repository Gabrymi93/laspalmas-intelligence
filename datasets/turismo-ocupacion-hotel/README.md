# turismo-ocupacion-hotel

Tasa de ocupacion por habitacion en establecimientos hoteleros de
**Las Palmas de Gran Canaria** (35016), serie 2009-2026.

## Fuente

- ISTAC, cubo `C00065A_000001`
- Recurso CSV versionado: `.../datasets/ISTAC/C00065A_000001/1.73.csv`
- Granularidad: municipio x periodo x categoria de alojamiento
- Medida: `Tasa de ocupación por habitación`

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC |
| CLEAN | filtro 35016 + medida, todas las categorias, nulos conservados |
| MART | `mart_ocupacion_hotel` (media anual por categoria) |

El MART incluye las categorias con datos: las agregadas (`ESTRELLAS_S1`,
`ESTRELLAS_S2`, `_T`). Las categorias individuales (1-5 estrellas) estan en
CLEAN pero no tienen valores en esta serie.

## Ejecucion

```bash
make run/turismo-ocupacion-hotel
make publish
```
