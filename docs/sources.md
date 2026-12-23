# Fuentes de datos

| Fuente | Tipo | Datasets | Acceso |
|--------|------|----------|--------|
| **ISTAC** (datos.canarias.es) | CKAN + REST API | ~22K datasets | CSV/TSV/JSON vía API REST |
| **Ayuntamiento LPGC** (datosabiertos.laspalmasgc.es) | WordPress/Viavansi | ~200 datasets | DCAT RDF + CKAN DataStore API |
| **SITCAN** (opendata.sitcan.es) | CKAN geo | 174 datasets | Descarga ZIP (SHP) |
| **Eurostat** | SDMX | 28 datasets NUTS-3 | MCP connector |
| **MIVAU** (SERPAVI) | Excel/XLSX + visores | Alquiler por sección censal | Workbook 2011-2024 (68 MB) |
| **Colegio de Registradores** (opendata.registradores.org) | Open data CSV (ODbL) | Compraventas residenciales | CSV trimestral por provincia/CCAA/país |
| **Gobierno de Canarias** (datos.canarias.es) | CKAN | Registro General Turístico | CSV/XLSX/JSON |

## Endpoints API

### ISTAC
- **CKAN**: `https://datos.canarias.es/catalogos/estadisticas/api/3/action`
- **REST (cubos estadísticos)**: `https://datos.canarias.es/api/estadisticas/statistical-resources/v1.0/datasets/ISTAC/{CUBO}/{VERSION}.csv`
- **WFS (geografía)**: `https://datos.canarias.es/api/estadisticas/geographical-resources/indicadoresdemograficos/ows`

### Ayuntamiento LPGC
- **CKAN DataStore**: `http://apidatosabiertos.laspalmasgc.es/api/3/action`
- **DCAT RDF**: `http://datosabiertos.laspalmasgc.es/proxyFileCKAN.php?catalog=http://datosabiertos.laspalmasgc.es/catalog.rdf`
- **ArcGIS REST**: `https://sit.laspalmasgc.es/server/rest/services/opendata/{capa}/MapServer`
- **GTFS Guaguas Municipales (feed oficial)**: `https://www.guaguas.com/transit/google_transit.zip`

### SITCAN
- **CKAN**: `https://opendata.sitcan.es/api/3/action`

### MIVAU — SERPAVI
- **Portal**: `https://www.mivau.gob.es/vivienda/alquila-bien-es-tu-derecho/serpavi`
- **Workbook**: `https://cdn.mivau.gob.es/portal-web-mivau/vivienda/serpavi/2026-03_09_bd_SERPAVI_2011-2024%20-%20DEFINITIVO%20WEB_v2.xlsx`
- Hoja `Secciones censales` (formato ancho; unpivot en `datasets/serpavi-alquiler/sql/clean.sql`).

### Colegio de Registradores
- **Portal open data**: `https://opendata.registradores.org/`
- **CSV**: `https://opendata.registradores.org/data-integration/compraventas-residencial-trimestres-provincias-es/RP_ComprvResid_2007-2t2026.csv`
- Requiere User-Agent de navegador (WAF); el CSV está separado por `;`.

### Gobierno de Canarias — Registro General Turístico
- **Dataset**: `https://datos.canarias.es/catalogos/general/dataset/establecimientos-extrahoteleros-de-tipologia-vivienda-vacacional-inscritos-en-el-registro`
- Corte de viviendas vacacionales inscritas, con latitud/longitud.

### Nuevos datasets (pipeline toolkit)
Los cuatro datasets de vivienda usan `datasets/<slug>/dataset.yml` y se ejecutan
con `make run/<slug>` (no tienen script en `ingest/`).

### Geocodificación de viviendas vacacionales
- `ingest/geocode_viviendas_vacacionales.py` completa las VV sin coordenadas con
  **CartoCiudad (IGN)**: `https://www.cartociudad.es/geocoder/api/geocoder/`
- Salida: `parquet/vivienda/viviendas_vacacionales_geocodificadas.parquet` (una
  fila por establecimiento, con coordenadas finales, origen y precisión).
- Ejecutar con `make geocode_vv`; es incremental (reutiliza resultados previos).
- Se usa `direccion` + `codigo_postal` y se valida `muniCode=35016` / `provinceCode=35`.

## Scripts de ingest

Cada script en `ingest/` descarga de una fuente y produce archivos Parquet en `parquet/`.

| Script | Fuente | Dataset |
|--------|--------|---------|
| `istac_population.py` | ISTAC | Población histórica |
| `istac_employment.py` | ISTAC | Paro registrado |
| `istac_renta.py` | ISTAC | Renta bruta |
| `istac_empresas.py` | ISTAC | Empresas por tamaño |
| `istac_autonomos.py` | ISTAC | Autónomos (cuenta propia) |
| `fetch_tourism.py` | ISTAC | Turismo (ocupación, pernoctaciones, gasto) |
| `fetch_poblacion_secciones.py` | ISTAC WFS | Población por sección censal |
| `fetch_geografia_wfs.py` | ISTAC WFS | Distritos, barrios, secciones |
| `fetch_urbanismo_sitcan.py` | SITCAN | PGO, planeamiento |
| `fetch_gtfs.py` | Guaguas Municipales (ZIP GTFS oficial) | GTFS (rutas, viajes, horarios, paradas, calendario) |
| `fetch_atestados.py` | Ayto LPGC | Atestados policía (accidentes) |
| `fetch_sitycleta.py` | Ayto LPGC | Estaciones Sitycleta |
| `fetch_callejero.py` | Ayto LPGC | Callejero municipal |
| `fetch_calidad_aire.py` | Ayto LPGC | Calidad del aire (Gemelo Digital: sensores propios + estaciones Gob. de Canarias) |
| `geocode_viviendas_vacacionales.py` | IGN CartoCiudad | Coordenadas geocodificadas de VV sin lat/lon |
