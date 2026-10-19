# renta-municipio

Renta bruta media por municipio de **Las Palmas de Gran Canaria**, 2015-2023.

## Fuente

- ISTAC, cubo `E30325A_000002`
- Recurso CSV versionado: `.../datasets/ISTAC/E30325A_000002/2.3.csv`
- Medidas: sueldos, pensiones, prestaciones de desempleo, otras prestaciones,
  otros ingresos.

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC |
| CLEAN | filtro 35016, `year`, medida/valor |
| MART | `mart_renta_municipio` (una fila por ano y fuente de ingreso) |

## Ejecucion

```bash
make run/renta-municipio
make publish
```
