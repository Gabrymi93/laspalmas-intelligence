# serpavi-alquiler

Alquiler de **vivienda habitual** (declarado) por sección censal de Las Palmas
de Gran Canaria, 2011-2024.

## Fuente

- Ministerio de Vivienda y Agenda Urbana (MIVAU), SERPAVI:
  `https://www.mivau.gob.es/vivienda/alquila-bien-es-tu-derecho/serpavi`
- Fichero: `2026-03_09_bd_SERPAVI_2011-2024 - DEFINITIVO WEB_v2.xlsx`
- Hoja usada: `Secciones censales`
- Métricas: número de testigos, alquiler mediano/P25/P75 en €/m²/mes,
  alquiler mensual mediano/P25/P75 en €, superficie mediana/P25/P75 en m²;
  separadas por vivienda colectiva (`VC`) y unifamiliar (`VU`).

## Capas

| Capa | Contenido |
|---|---|
| RAW | Workbook oficial (68 MB, 6 hojas) |
| CLEAN | filtro municipio 35016, unpivot métrica × año, formato largo |
| MART | `mart_serpavi_alquiler_secciones` (año × sección × tipo) |

## Ejecución

```bash
make run/serpavi-alquiler
make publish
```

## Notas

- Son **cánones efectivos declarados** (fuente fiscal), no precios de oferta.
- Excluye alquileres no declarados, estacionales/turísticos y otras tipologías.
- Las secciones SERPAVI (273 en la hoja, 271 con datos) corresponden a 2021; **273 de 275**
  coinciden con las secciones WFS 2022 de `parquet/geografia/` (faltan
  `D01_S012` y `D01_S044`).
- Validación: la suma de testigos `VC` 2023 en las secciones de LPGC es
  **20.438**, exactamente el dato municipal publicado en el informe SERPAVI 2025.
- En 2023 la mediana municipal es 7,7 €/m²/mes (P25 5,8; P75 10,1).
