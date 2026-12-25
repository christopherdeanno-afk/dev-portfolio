# Personal Records Manager Example

> **STATUS: WORKING ATTACHMENT AND HARDENING EXAMPLE FOR VERSION 0.3.1**
>
> **DONE:** local records, required/optional attachment fields, general attachments, preview policy, browser/CLI management, staged multi-file edits, verification, backup, and restore.
>
> **NOT FINISHED:** authentication, cloud storage, malware scanning, collaborative access, and production hosting.

Run:

```bash
python -m python_application_starter_kit init-db --config examples/personal_records_manager/app_config.json

python -m python_application_starter_kit serve --config examples/personal_records_manager/app_config.json
```

The browser binds to loopback by default. Use this example to exercise `tests/test_attachments_v04.py` and `tests/test_pass04a_hardening.py`, not as a public document-management server.
