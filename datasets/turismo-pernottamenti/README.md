# turismo-pernottamenti

Pernoctaciones mensuales en **Gran Canaria**, serie 2010-2026.

## Fuente

- ISTAC, cubo `C00065A_000063`
- Recurso CSV versionado: `.../datasets/ISTAC/C00065A_000063/1.11.csv`
- Filtro: medida `PERNOCTACIONES`, territorio `Gran Canaria`
- Dimensiones de tipo/nacionalidad: `_T` (total)

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC |
| CLEAN | filtro isla + medida, `year`/`month` |
| MART | `mart_pernottamenti_mensile` y `mart_pernottamenti_annuale` |

## Ejecucion

```bash
make run/turismo-pernottamenti
make publish
```
