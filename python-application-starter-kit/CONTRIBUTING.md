# Contributing

Read `START_HERE.md`, `CURRENT_STATE.md`, `TODO.md`, and `CONTINUE_WORK.md` before changing code.

## Minimum requirements for every work pass

- Complete one coherent vertical slice.
- Add tests for successful and failing behavior.
- Do not present a folder, flag, document, or stub as a working feature.
- Preserve explicit failure behavior and destructive confirmation.
- Update `CURRENT_STATE.md`, `TODO.md`, `CHANGELOG.md`, `WORK_LOG.md`, and the project manifests.
- Run compilation, tests, installation verification, and release packaging.

## Required commands

```bash
python -m compileall -q src scripts tests
python -m pytest -q
python scripts/verify_installation.py
```

## Commit style

Use clear imperative messages such as:

- `add transactional csv import`
- `fix sqlite wal restore replacement`
- `add local browser record forms`
- `document relationship limitations`
