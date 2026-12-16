# turismo-spesa-paesi

Gasto turistico en **Canarias** por pais de residencia, serie anual 2010-2017.

## Fuente

- ISTAC, cubo `C00028A_000382`
- Recurso CSV versionado: `.../datasets/ISTAC/C00028A_000382/1.3.csv`
- Filtro: medida `GASTO`, periodos anuales
- Unidad: la fuente 1.3 viene en miles de euros (`UNIT_MULT=3`); CLEAN la normaliza a euros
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
