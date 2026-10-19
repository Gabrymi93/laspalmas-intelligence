# indicadores-demograficos

Indicadores demograficos municipales de **Las Palmas de Gran Canaria** (35016),
serie 2008-2022.

## Fuente

- ISTAC, indicadores demograficos para municipios de Canarias
- Recurso CSV: `.../2008-2022_indicadores_demograficos_municipios_pmh.csv`
- Granularidad: municipio x ano
- Tabla ancha: poblacion, estructura de edad, indices demograficos, superficie
  y lugar de nacimiento.

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC, sin transformar |
| CLEAN | filtro municipio 35016, `date`/`year`, typing de las 45 columnas |
| MART | `mart_indicadores_trend` con los indicadores clave por ano |

El resto de columnas del CLEAN queda disponible para analisis ad hoc.

## Ejecucion

```bash
make run/indicadores-demograficos
make publish
```
