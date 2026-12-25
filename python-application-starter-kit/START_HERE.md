# START HERE — VERSION 0.3.1

> # DONE: PASS 04A HARDENS THE WORKING RELATIONSHIP AND ATTACHMENT CORE.
>
> # NOT FINISHED: THIS IS NOT AN AUTHENTICATED PLATFORM, CLOUD SERVICE, NATIVE APPLICATION, OR FINISHED COMMERCIAL PRODUCT.
>
> # NEXT: RUN THE VERIFIED CORE, READ THE FAILURE GUARANTEES, THEN CONTINUE FROM `CONTINUE_WORK.md`.

## Read in this order

1. `CURRENT_STATE.md`
2. `PASS_04A_HARDENING_REPORT.md`
3. `TODO.md`
4. `CONTINUE_WORK.md`
5. `RELEASE_CHECKLIST.md`
6. `GUMROAD_PRODUCT_BOUNDARY.md`

Historical reports remain in the archive. `PASS_04_ATTACHMENTS_REPORT.md` describes version 0.3.0 and is superseded wherever Pass 04A corrected its guarantees.

## First commands

```bash
python -m pip install -e .
python -m python_application_starter_kit doctor
python -m python_application_starter_kit status
python scripts/audit_project_truth.py
python scripts/verify_installation.py
python -m pytest
```

Run the attachment example:

```bash
python -m python_application_starter_kit init-db --config examples/personal_records_manager/app_config.json

python -m python_application_starter_kit serve --config examples/personal_records_manager/app_config.json
```

## DONE — WHAT YOU SHOULD EXPECT TO WORK

- Configuration validation and SQLite application generation.
- CRUD and direct enforced relationships.
- Safe append-import relationship handling.
- Browser and CLI attachment workflows.
- All-or-nothing browser create/update requests with multiple uploads.
- Streamed browser uploads and downloads.
- Preview-policy enforcement.
- Local CSRF, Origin, and Host protections.
- Backup format v3 and rollback-safe restore.
- Recovery from an interrupted restore marker.
- Standalone project generation and isolated wheel installation.

## NOT FINISHED — DO NOT ASSUME

- Authentication or user permissions.
- Safe deployment to a public or untrusted network.
- Cloud object storage.
- Malware scanning or deep MIME inspection.
- Many-to-many relationship design.
- Destructive migration planning and rollback.
- API generation, native desktop/mobile output, installers, signing, or updates.
- A final commercial license or platform-tested buyer manual.

## Safety rule

The browser binds to loopback by default. Do not use `--allow-remote` on an untrusted network. CSRF and origin defenses reduce browser-originated attacks; they do not replace authentication or authorization.

## Before changing code

Run the focused hardening tests first:

```bash
python -m pytest -q tests/test_pass04a_hardening.py
```

Then run the full suite. Add a failing regression test before weakening any restore, attachment, or browser-security guarantee.
