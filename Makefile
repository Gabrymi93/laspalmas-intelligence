.PHONY: all refresh population employment urbanismo tourism gtfs \
        renta atestados geografia poblacion_secciones sitycleta gtfs_stops \
        empresas autonomos callejero aire vivienda \
        queries status validate venv dashboard \
        run-all publish verify-artifacts test dev \
        refresh-artifacts refresh-legacy

VENV = .venv
PYTHON = $(VENV)/bin/python3
TOOLKIT ?= $(VENV)/bin/toolkit
DATASETS = datasets

all: venv refresh validate queries status

$(VENV):
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip -q
	$(PYTHON) -m pip install -r requirements.txt -q

venv: $(VENV)

# --- Pipeline toolkit (migracion al estandar DataCivicLab) ---
# make dev              instala toolkit + dev deps desde pyproject
# make run/<slug>       ejecuta raw -> clean -> mart de un dataset
# make run-all          ejecuta todos los datasets migrados
# make check/<slug>     estado + readiness
# make publish          copia clean/mart a artifacts/ + manifest
# make verify-artifacts verifica integridad del manifest
# make test             contract tests
DEV_STAMP = $(VENV)/.dev-installed

dev: $(DEV_STAMP)

$(DEV_STAMP): pyproject.toml | $(VENV)
	$(PYTHON) -m pip install -q --disable-pip-version-check -e ".[pipeline,dev]"
	@touch $(DEV_STAMP)

run/%: dev
	$(TOOLKIT) run --config $(DATASETS)/$*/dataset.yml

run-all: dev
	@set -e; \
	for cfg in $(DATASETS)/*/dataset.yml; do \
		echo "==> $$cfg"; \
		$(TOOLKIT) run --config "$$cfg"; \
	done

check/%: dev
	$(TOOLKIT) inspect --config $(DATASETS)/$*/dataset.yml

publish: dev
	$(PYTHON) bin/publish_artifacts.py

verify-artifacts: dev
	$(PYTHON) bin/verify_artifacts.py

test: dev
	$(PYTHON) -m pytest tests/ -q

# Refresh dividido: toolkit (artifacts) vs legacy (parquet)
LEGACY_REFRESH_TARGETS = employment urbanismo geografia poblacion_secciones \
                          gtfs sitycleta gtfs_stops callejero aire

refresh-artifacts: dev
	$(MAKE) run-all
	$(PYTHON) bin/publish_artifacts.py
	$(PYTHON) bin/verify_artifacts.py
	$(PYTHON) -m pytest tests/ -q

refresh-legacy: venv
	$(MAKE) $(LEGACY_REFRESH_TARGETS)

# ETL targets — each downloads raw data and converts to Parquet
# Failures propagate: if a dataset is broken, validate catches it
refresh: population employment urbanismo tourism gtfs renta atestados \
         geografia poblacion_secciones sitycleta gtfs_stops empresas autonomos callejero aire

population: venv
	$(PYTHON) ingest/istac_population.py
	$(PYTHON) bin/csv2parquet.py

employment: venv
	$(PYTHON) ingest/istac_employment.py
	$(PYTHON) bin/csv2parquet.py

urbanismo: venv
	$(PYTHON) ingest/fetch_urbanismo_sitcan.py

tourism: venv
	$(PYTHON) ingest/fetch_tourism.py

gtfs: venv
	$(PYTHON) ingest/fetch_gtfs.py

renta: venv
	$(PYTHON) ingest/istac_renta.py

atestados: venv
	$(PYTHON) ingest/fetch_atestados.py

geografia: venv
	$(PYTHON) ingest/fetch_geografia_wfs.py

poblacion_secciones: venv
	$(PYTHON) ingest/fetch_poblacion_secciones.py

sitycleta: venv
	$(PYTHON) ingest/fetch_sitycleta.py

gtfs_stops: venv
	$(PYTHON) ingest/fetch_gtfs_stops.py

empresas: venv
	$(PYTHON) ingest/istac_empresas.py

autonomos: venv
	$(PYTHON) ingest/istac_autonomos.py

callejero: venv
	$(PYTHON) ingest/fetch_callejero.py

aire: venv
	$(PYTHON) ingest/fetch_calidad_aire.py

vivienda: venv
	$(PYTHON) ingest/istac_vivienda_vacacional.py
	$(PYTHON) bin/csv2parquet.py

# Analysis
queries: venv
	$(PYTHON) bin/run_queries.py

validate: venv
	$(PYTHON) bin/validate.py

status: venv
	$(PYTHON) bin/run_status.py

# Dashboard
dashboard: venv
	$(PYTHON) -m streamlit run dashboard/app.py --server.port 8501 --server.headless true
