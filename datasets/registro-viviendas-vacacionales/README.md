# registro-viviendas-vacacionales

Viviendas vacacionales inscritas en el **Registro General Turístico de
Canarias** en el municipio de Las Palmas de Gran Canaria.

## Fuente

- Gobierno de Canarias, datos abiertos:
  `https://datos.canarias.es/catalogos/general/dataset/establecimientos-extrahoteleros-de-tipologia-vivienda-vacacional-inscritos-en-el-registro`
- Licencia: aviso legal del Gobierno de Canarias.
- Corte del registro; el portal lo actualiza con frecuencia.
- Campos: id de establecimiento, modalidad, tipología, dirección, municipio,
  localidad, código postal, dormitorios, plazas, latitud, longitud.

## Capas

| Capa | Contenido |
|---|---|
| RAW | CSV completo de Canarias |
| CLEAN | filtro municipio LPGC, coordenadas normalizadas y flags de calidad |
| MART | `mart_viviendas_vacacionales_postal` (por código postal) y `mart_viviendas_vacacionales_resumen` |

## Ejecución

```bash
make run/registro-viviendas-vacacionales
make publish
```

## Notas

- **Inscrita ≠ activa**: el registro contiene el stock autorizado, no los
  anuncios realmente activos ni la ocupación.
- Una parte relevante de los registros LPGC tiene coordenadas ausentes o a
  cero (~34% al 2026-12-23: 1.629 de 4.735): el mapa o la asignación a
  secciones requiere geocodificar las direcciones.
- El nombre comercial del establecimiento no se conserva en CLEAN.
