# Arquitectura del repositorio

## Estructura de directorios

```
laspalmas-intelligence/
├── datasets/           # datasets migrados (dataset.yml + sql/clean.sql + sql/mart_*.sql)
├── artifacts/          # artifact de publicacion (clean + mart + manifest.json), committeado
├── out/                # output de ejecucion toolkit (raw/clean/mart/run), gitignored
├── bin/                # utilidades (runner queries, status, validación, csv2parquet, publish)
├── ingest/             # scripts legacy de descarga por fuente (ETL)
├── parquet/            # datos limpios legacy en Parquet (dashboard/analisis no migrados)
│   ├── poblacion/      # población + indicadores + secciones
│   ├── empleo/         # paro registrado sexo/edad + sexo/ocupación
│   ├── economia/       # renta bruta, empresas, autónomos
│   ├── movilidad/      # GTFS + atestados policía + sitycleta
│   ├── turismo/        # ocupación, pernoctaciones, gasto
│   ├── urbanismo/      # PGO + planes parciales (GeoParquet)
│   ├── ambiente/       # calidad del aire (Gemelo Digital)
│   └── geografia/      # distritos, barrios, secciones, callejero
├── sql/                # 46 consultas DuckDB legacy (#001-#046)
├── tests/              # contract tests de datasets y artifacts
├── meta/
│   ├── catalog.json    # inventario completo de fuentes y datasets
│   └── next-session.md # plan para próxima sesión
├── docs/               # documentación
├── explore/            # informes de análisis
├── .venv/              # entorno virtual Python
├── pyproject.toml      # dependencias y extras (pipeline, dashboard, dev)
├── requirements.txt    # dependencias legacy
├── requirements.lock   # versiones precisas
└── Makefile            # automatización
```

## Makefile

| Comando | Acción |
|---------|--------|
| `make venv` | Crear .venv e instalar dependencias |
| `make refresh` | Descargar y actualizar todos los datasets legacy |
| `make validate` | Validar integridad de datasets legacy (rows, año) |
| `make queries` | Ejecutar las consultas SQL legacy |
| `make status` | Resumen de datasets legacy y filas |
| `make all` | venv + refresh + validate + queries + status |
| `make dev` | Instalar toolkit + deps dev desde pyproject (stamp en .venv) |
| `make run/<slug>` | Pipeline toolkit raw → clean → mart de un dataset migrado |
| `make check/<slug>` | Estado + readiness del dataset migrado |
| `make run-all` | Pipeline toolkit de todos los datasets migrados |
| `make publish` | Copiar clean/mart a `artifacts/` + manifest |
| `make verify-artifacts` | Verificar sha256 y filas del manifest |
| `make test` | Contract tests de datasets y artifacts |

Cada dataset tiene su propio target (e.g. `make population`, `make empresas`, `make callejero`).

## DuckDB

- **Versión**: 1.5.4 via Python (package pip).
- **Spatial extension**: `ST_Transform` requiere dos SRID + `ST_FlipCoordinates`:
  ```sql
  ST_Transform(ST_FlipCoordinates(geom), 'EPSG:4326', 'EPSG:32628')
  ```
- El CLI `duckdb` del sistema puede estar en otra versión. Usar siempre `.venv/bin/python3`.

## Migracion a toolkit (en curso)

El nucleo tabular se esta migrando al estandar DataCivicLab:

```
datasets/<slug>/dataset.yml  →  toolkit run  →  out/data/{raw,clean,mart}/<slug>/
        │                                        │
        │  sql/clean.sql + mart_*.sql            ↓
        └────────────────────→  artifacts/ (clean + mart + manifest.json)
```

- `out/` esta en `.gitignore`: es output de ejecucion, no se commitea.
- `artifacts/` se commitea **deliberadamente** como artifact de publicacion:
  solo `clean` + `mart`, con `manifest.json` (sha256, filas, columnas, commit,
  `git_dirty` y `coverage`). `git_commit` es el HEAD del sorgente al publicar
  (puede ser el commit precedente al de los artifact) y `git_dirty` ignora
  deliberadamente los cambios bajo `artifacts/`.
- `make publish` copia los outputs y regenera el manifest.
- `make verify-artifacts` comprueba integridad.
- `meta/coverage.json` define por dataset `scope`, `grain`, `frequency`,
  `latest_period` y `partial_years`; se publica dentro del manifest para que
  dashboard/analisis no traten anos parciales como completos.
- La dashboard usa `dashboard/utils/sources.py`: va a `artifacts/` para los
  datasets migrados y mantiene un fallback explicitamente declarado a
  `parquet/` para los que siguen legacy.
- `parquet/` sigue siendo el output legacy para dashboard y analisis no migrados.
- Urbanismo, geografia, GTFS, callejero y calidad del aire quedan fuera de esta
  fase: el toolkit no soporta spatial y varias fuentes requieren script custom.

## CI/CD

| Workflow | Trigger | Acción |
|----------|---------|--------|
| `ci.yml` | push/PR a main | make test + make verify-artifacts + make queries + make status |
| `refresh.yml` | Lun 6:00 + manual | make refresh → make validate → make queries → commit si hay cambios |

### Refresh semanal
1. Descarga datos de ISTAC, SITCAN, Ayto LPGC
2. Valida integridad (make validate)
3. Ejecuta queries (make queries)
4. Si hay cambios, commit automatico
5. Si falla, crea issue de notificación

Si algún target falla, el workflow falla (no `|| echo`). No hay commit parcial.
