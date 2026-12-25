# Private Export Probe Usage

## 1. Profile the giant export locally

```bash
python3 38_DEVELOPER_TOOLS/export_fixture_builder/chatgpt_export_probe.py profile \
  --source /path/to/chatgpt-export.zip \
  --output /path/to/conversation-foundry-profile.json
```

For a partial reconnaissance scan:

```bash
python3 38_DEVELOPER_TOOLS/export_fixture_builder/chatgpt_export_probe.py profile \
  --source /path/to/chatgpt-export.zip \
  --output /path/to/profile-first-500.json \
  --max-conversations 500
```

Review the report before sharing it.

## 2. Pick representative structural signatures

Each signature reports a `first_index`. Use selected zero-based indexes to extract only the records needed for compatibility work.

## 3. Extract a tiny exact-value sample

```bash
python3 38_DEVELOPER_TOOLS/export_fixture_builder/chatgpt_export_probe.py extract \
  --source /path/to/chatgpt-export.zip \
  --output /path/to/tiny-sample.json \
  --index 0 --index 421 --index 9102
```

The tool also writes `tiny-sample.json.manifest.json` with selected indexes and the sample SHA-256.

Exact samples remain private data. Inspect them manually before handing them to another system.
