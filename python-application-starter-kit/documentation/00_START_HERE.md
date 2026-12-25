# 00 — Start Here

> **STATUS: WORKING RELATIONSHIP-AWARE LOCAL APPLICATION CORE**

This kit turns JSON entity definitions into real local SQLite applications with CLI and browser operation. Direct relationships can create real foreign keys, deletion policies, readable selectors, and relationship-aware imports.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest

python scripts/initialize_database.py \
  --config examples/inventory_and_lending/app_config.json

python scripts/load_sample_data.py \
  --config examples/inventory_and_lending/app_config.json \
  --input examples/inventory_and_lending/sample_data/sample_data.json \
  --replace

PYTHONPATH=src python -m python_application_starter_kit serve \
  --config examples/inventory_and_lending/app_config.json \
  --open-browser
```

Read `CURRENT_STATE.md` and `PASS_03_RELATIONSHIPS_REPORT.md` before relying on feature flags or product claims. A flag can still describe a planned capability that the engine does not implement.
