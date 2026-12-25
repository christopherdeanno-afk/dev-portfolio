# Start Here — RowFoundry 1.0.3

> **DONE:** local CRUD, relationships, attachments, backup/restore, and a protected loopback browser workflow.
>
> **NOT FINISHED:** public hosting, authentication, and Windows/macOS buyer validation.
>
> **NEXT:** verify the V1 release, then continue from `CONTINUE_WORK.md`.

## Read in this order

1. `README.md`
2. `BUYER_QUICKSTART.md` (for a downloaded-product walkthrough)
3. `CURRENT_STATE.md`
4. `V1_RELEASE_NOTES.md`
5. `PRODUCT_BOUNDARY.md`
6. `TODO.md`
7. `CONTINUE_WORK.md`

The `PASS_*` reports and `WORK_LOG.md` preserve the legacy implementation history. They are not the current product boundary.

## First commands

```bash
python -m pip install -e ".[dev]"
rowfoundry doctor
rowfoundry status
rowfoundry init-db --config examples/personal_records_manager/app_config.json
rowfoundry serve --config examples/personal_records_manager/app_config.json
```

Before a release build, run:

```bash
python -m compileall -q src scripts tests
python -m pytest -vv -p no:cacheprovider
python -m ruff check .
python -m ruff format --check .
python -m mypy
python scripts/package_release.py
```
