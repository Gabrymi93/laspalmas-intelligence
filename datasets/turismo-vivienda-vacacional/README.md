# turismo-vivienda-vacacional

Viviendas vacacionales en **Las Palmas de Gran Canaria** (35016), serie
mensual 2019-2026.

## Fuente

- ISTAC, cubo `C00065A_000061`
- Recurso TSV versionado: `.../datasets/ISTAC/C00065A_000061/1.27.tsv`
- Medidas: viviendas disponibles/reservadas, plazas, estancia media,
  ingresos y tasa de reserva.

## Capas

| Capa | Contenido |
|---|---|
| RAW | TSV original del ISTAC |
| CLEAN | filtro 35016, `year`/`month`, 6 medidas |
| MART | `mart_vivienda_vacacional_mensile` y `mart_vivienda_vacacional_estacional` |

## Ejecucion

```bash
make run/turismo-vivienda-vacacional
make publish
```
