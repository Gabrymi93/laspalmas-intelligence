# turismo-spesa-paesi

Gasto turistico en **Canarias** por pais de residencia, serie anual 2010-2017.

## Fuente

- ISTAC, cubo `C00028A_000382`
- Recurso CSV versionado: `.../datasets/ISTAC/C00028A_000382/1.0.csv`
- Filtro: medida `GASTO`, periodos anuales
- Granularidad: ano x pais de residencia

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC |
| CLEAN | filtro medida y periodos anuales, `year`, pais |
| MART | `mart_spesa_paesi` (gasto anual por pais) |

## Ejecucion

```bash
make run/turismo-spesa-paesi
make publish
```
