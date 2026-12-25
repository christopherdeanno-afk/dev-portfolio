# Scripts

These scripts exist to make AI-generated and contractor-fixed builds safer.

## Recommended order

```bash
python3 scripts/check_config.py
python3 scripts/validate_routes.py
python3 scripts/generate_file_tree.py
sh scripts/run_local_self_check.sh
```

## RunPod

```bash
sh scripts/runpod_start_website.sh
sh scripts/runpod_self_check.sh
```

## Notes

The Python scripts are intentionally simple placeholders. Future contractors can expand them instead of inventing a new tooling folder.


## Additional Architect-Pass Scripts

- `verify_scaffold_integrity.py`: checks required docs, scripts, routes, and stub markers.
- `create_source_zip.py`: creates a clean source-only zip for AI or contractor handoff.


## Static preflight

`preflight_static_inspect.py` checks relative imports, core config key presence, and non-empty critical docs without requiring npm packages.

```bash
python3 scripts/preflight_static_inspect.py
```
