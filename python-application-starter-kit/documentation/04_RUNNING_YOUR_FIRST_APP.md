# 04 — Running Your First App

> **STATUS: WORKING**

```bash
python scripts/initialize_database.py \
  --config examples/personal_records_manager/app_config.json

python scripts/load_sample_data.py \
  --config examples/personal_records_manager/app_config.json \
  --input examples/personal_records_manager/sample_data/sample_data.json \
  --replace

PYTHONPATH=src python -m python_application_starter_kit list record \
  --config examples/personal_records_manager/app_config.json
```

Create a record:

```bash
PYTHONPATH=src python -m python_application_starter_kit create record \
  --config examples/personal_records_manager/app_config.json \
  --data '{"title":"Insurance document","status":"active"}'
```

Open the browser UI with:

```bash
PYTHONPATH=src python -m python_application_starter_kit serve \
  --config examples/personal_records_manager/app_config.json \
  --open-browser
```

Run `python -m python_application_starter_kit --help` with `PYTHONPATH=src`, or install the project and use `python-app-kit --help`.
