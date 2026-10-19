# Contribuir

Gracias por tu interés en **laspalmas-intelligence**. Este es un proyecto OSINT ciudadano, abierto a contribuciones que mejoren la calidad, cobertura o análisis de los datos.

## Cómo contribuir

### Reportar problemas
- Abre un [issue](https://github.com/Gabrymi93/laspalmas-intelligence/issues) describiendo el problema.
- Incluye: fuente del error, query SQL si aplica, y comportamiento esperado vs real.

### Sugerir fuentes o datasets
- Abre un issue con la etiqueta `nueva-fuente`.
- Indica: URL, formato, frecuencia de actualización, licencia y granularidad.
- Si ya existe un script de ingest similar, menciona la referencia.

### Añadir una query
1. Crea un archivo `sql/XXX_descripcion.sql` (usa el número disponible más cercano).
2. Sigue el estilo existente:
   - Comentario inicial en español describiendo la query
   - Código SQL legible, con CTEs cuando sea necesario
   - Sin columnas duplicadas ni SELECT *
3. Verifica que funciona con `make queries`.

### Añadir un dataset (estandar DataCivicLab)

1. Crea `datasets/<slug>/dataset.yml` con `raw.sources`, `clean` y `mart`.
2. Escribe `sql/clean.sql` (solo desde `raw_input`) y `sql/mart_*.sql`
   (solo desde `clean_input`).
3. Verifica la pipeline:

   ```bash
   make run/<slug>
   make check/<slug>
   make publish
   make test
   ```

4. Documenta la fuente y sus quirks en `datasets/<slug>/README.md` y `notes.md`.
5. Actualiza `meta/catalog.json` y la tabla de datasets del README.

### Añadir un dataset legacy (solo fuentes no soportadas)

Solo para fuentes que el toolkit no cubre (spatial, GTFS, scripts custom):

1. Crea el script de ingest en `ingest/` (ver ejemplos existentes).
2. Los datos limpios van en `parquet/<dominio>/`.
3. Actualiza `meta/catalog.json` y añade la query en `sql/`.
4. Verifica con `make queries && make status`.

### Modificar el pipeline
- Los scripts en `ingest/` son ETL independientes para cada fuente.
- Los scripts en `bin/` son utilidades transversales (runner queries, status).
- No uses pandas para transformaciones pesadas; prefiere DuckDB directo.

## Estilo

| Elemento | Regla |
|----------|-------|
| **Código** | en inglés (nombres de variables, funciones) |
| **Documentación** | en español (comentarios SQL, README, issues) |
| **SQL** | CTEs descriptivas, `JOIN` explícito, alias claros |
| **Python** | `snake_case`, type hints, docstrings |
| **Makefile** | targets con dependencias vía `.venv/bin/python3` |

## Entorno de desarrollo

```bash
make venv          # crear .venv e instalar dependencias
make refresh       # descargar datos (requiere internet)
make run-all       # pipeline toolkit de los datasets migrados
make test          # contract tests
make queries       # validar queries legacy (35, 0 errores esperados)
make status        # resumen de datasets legacy
```

## Licencia

Al contribuir, aceptas que tus contribuciones se distribuyan bajo la licencia **MIT** del proyecto.
