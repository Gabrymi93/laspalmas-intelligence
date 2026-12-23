# renta-media-secciones

Indicadores de renta media y mediana por **sección censal** de Las Palmas de
Gran Canaria, año 2023.

## Fuente

- ISTAC, cubo `E30325A_000054` (Indicadores de renta media y mediana.
  Secciones de Canarias. Año 2023)
- URL: `https://datos.canarias.es/api/estadisticas/statistical-resources/v1.0/datasets/ISTAC/E30325A_000054/1.0.csv`
- Granularidad: sección censal × medida
- Medidas: renta neta media por hogar, por persona y por unidad de consumo
  (media y mediana); renta bruta media por hogar y por persona.

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV original del cubo ISTAC |
| CLEAN | filtro municipio 35016, `seccion_code` derivado (`D01_S001`) |
| MART | `mart_renta_media_secciones` (una fila por año y sección) |

## Ejecución

```bash
make run/renta-media-secciones
make publish
```

## Notas

- Este dataset aporta el **nivel** de renta en euros. `renta-secciones` (ya
  existente) contiene la **composición porcentual** por fuente de ingresos.
- La `seccion_code` se alinea con `parquet/geografia/dim_hierarchy.parquet` y
  con `serpavi-alquiler`.
