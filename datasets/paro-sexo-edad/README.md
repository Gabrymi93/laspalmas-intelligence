# paro-sexo-edad

Paro registrado por sexo y grupo de edad en **Las Palmas de Gran Canaria**
(35016), serie mensual desde 2008.

## Fuente

- ISTAC, cubo `E59021A_000008`
- Recurso CSV versionado: `.../datasets/ISTAC/E59021A_000008/1.64.csv`
- Granularidad: municipio x mes x sexo x grupo de edad

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC |
| CLEAN | filtro 35016, `year`/`month`, normalizacion de sexo/edad |
| MART | `mart_paro_trend` (mensual total/hombres/mujeres) y `mart_paro_edad` (media anual por edad) |

## Ejecucion

```bash
make run/paro-sexo-edad
make publish
```
