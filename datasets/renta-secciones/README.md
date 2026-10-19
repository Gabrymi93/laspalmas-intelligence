# renta-secciones

Renta bruta media por **seccion censal** de Las Palmas de Gran Canaria,
2015-2023.

## Fuente

- ISTAC, cubos `E30325A_000014` a `E30325A_000055` (uno por ano)
- Granularidad: seccion censal x medida
- Medidas: sueldos, pensiones, prestaciones de desempleo, otras prestaciones,
  otros ingresos.

## Capas

| Capa | Contenido |
|---|---|
| RAW | 9 CSV originales (uno por ano) |
| CLEAN | filtro municipio 35016, `seccion_code` derivado, `year` inyectado |
| MART | `mart_renta_secciones` (una fila por ano y seccion) |

## Ejecucion

```bash
make run/renta-secciones
make publish
```
