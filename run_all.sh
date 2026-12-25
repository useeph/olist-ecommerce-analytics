#!/usr/bin/env bash
# End-to-end pipeline (equivalent to `make all`). Works in Git Bash on Windows, macOS and Linux.
set -euo pipefail
cd "$(dirname "$0")"

if [ -x .venv/Scripts/python ]; then PY=.venv/Scripts/python
elif [ -x .venv/bin/python ]; then PY=.venv/bin/python
else
  python -m venv .venv
  if [ -x .venv/Scripts/python ]; then PY=.venv/Scripts/python; else PY=.venv/bin/python; fi
  "$PY" -m pip install -r requirements.txt
fi

docker compose up -d --wait
"$PY" scripts/download_data.py "$@"
"$PY" scripts/load_data.py
"$PY" scripts/run_analysis.py
"$PY" scripts/derived_metrics.py
"$PY" scripts/make_charts.py
echo "Done. Results in outputs/ and reports/figures/. Stop the DB with: docker compose down"
