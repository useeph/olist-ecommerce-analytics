# End-to-end pipeline. On Windows without `make`, use ./run_all.sh (Git Bash) instead.
ifeq ($(OS),Windows_NT)
PY ?= .venv/Scripts/python
else
PY ?= .venv/bin/python
endif

.PHONY: all venv up data load analyze charts down clean

all: up data load analyze charts

venv:
	python -m venv .venv
	$(PY) -m pip install -r requirements.txt

up:
	docker compose up -d --wait

data:
	$(PY) scripts/download_data.py

load:
	$(PY) scripts/load_data.py

analyze:
	$(PY) scripts/run_analysis.py
	$(PY) scripts/derived_metrics.py

charts:
	$(PY) scripts/make_charts.py

down:
	docker compose down

clean:
	docker compose down -v
