# autonomos-sectores

Trabajadores autonomos por sector economico en **Las Palmas de Gran Canaria**
(35016), serie 2010-2025.

## Fuente

- ISTAC, cubo `E58015B_000054`
- Filtro: `EMPLEOS_CUENTA_PROPIA`, actividad economica desagregada, sexo total
- Recurso CSV versionado: `.../datasets/ISTAC/E58015B_000054/1.76.csv`

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC |
| CLEAN | filtro 35016 y actividad desagregada, `year`/`month` |
| MART | `mart_autonomos_sectores` (media anual y peso por sector) |

## Ejecucion

```bash
make run/autonomos-sectores
make publish
```
