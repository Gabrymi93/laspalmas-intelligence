# poblacion-serie-historica

Serie historica de poblacion de **Las Palmas de Gran Canaria** (municipio 35016)
desde 1986 hasta la ultima publicacion del ISTAC.

## Fuente

- ISTAC, cubo `C00025A_000002`
- Recurso CSV versionado: `.../datasets/ISTAC/C00025A_000002/1.4.csv`
- Granularidad: municipio
- Medidas: `POBLACION`, `POBLACION_VA` (variacion anual), `POBLACION_TVA`
  (tasa de variacion anual)

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del ISTAC, sin transformar |
| CLEAN | filtro municipio 35016, typing, columnas normalizadas |
| MART | `mart_poblacion_trend` (una fila por ano) y `mart_poblacion_serie` (serie larga) |

## Ejecucion

```bash
toolkit run --config datasets/poblacion-serie-historica/dataset.yml
make publish
```

## Notas

- `NOTAS_OBSERVACION#es` y `CONFIDENCIALIDAD_OBSERVACION#es` estan vacias para
  el municipio: se descartan en `clean.sql`.
- `ESTADO_OBSERVACION` se conserva porque identifica valores no disponibles.
- La version `1.4` de la URL es parte del contrato: si ISTAC publica una version
  nueva, actualizarla y documentar el cambio.
