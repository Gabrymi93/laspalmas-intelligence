# empresas-estrato

Empresas inscritas en la Seguridad Social por intervalo de asalariados en
**Las Palmas de Gran Canaria** (35016), serie 2012-2026.

## Fuente

- ISTAC, cubo `E58028A_000005`
- Recurso CSV versionado: `.../datasets/ISTAC/E58028A_000005/2.67.csv`
- Granularidad: municipio x periodo x estrato de asalariados
- Estratos: Total, 1-9, 10-49, 50-249, 250+

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC |
| CLEAN | filtro 35016, `year`/`month`, etiquetas de estrato |
| MART | `mart_empresas_total` (total anual) y `mart_empresas_estrato` (media anual y peso por estrato) |

## Ejecucion

```bash
make run/empresas-estrato
make publish
```
