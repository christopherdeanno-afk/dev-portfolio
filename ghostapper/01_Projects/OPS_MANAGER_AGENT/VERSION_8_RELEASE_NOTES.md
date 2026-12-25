# VERSION_8_RELEASE_NOTES

Generated: 2026-05-02

## Verdict

Version 8 is an operator/remote-target hardening pass on top of Version 7.

It does not add fake live RunPod control or fake cloud integrations. It makes the existing remote/SSH skeleton stricter, more honest, and safer.

## What Changed

### Remote target registry parsing

Added real parsing for `memory/REMOTE_ACCESS_INDEX.md`.

Supported formats:

1. Markdown table:

```markdown
| Name | SSH Target | Environment | Access Level | Status | Credential Location | Notes |
|---|---|---|---|---|---|---|
| training-test | root@example.invalid | TRAINING | READ_ONLY | ACTIVE | memory/SECRET_LOCATIONS.md | Example |
```

2. Key/value block:

```markdown
## training-test
SSH target: root@example.invalid
Environment: TRAINING
Access level: READ_ONLY
Status: ACTIVE
Credential location: memory/SECRET_LOCATIONS.md
```

### Safer SSH behavior

Remote SSH now requires a parseable configured target. A raw substring in `REMOTE_ACCESS_INDEX.md` is no longer enough.

Blocked remote attempts now save transcripts, so there is evidence even when SSH is not attempted.

### Production warning behavior

Remote targets labeled `PRODUCTION` require explicit approval for non-read-only commands before execution is attempted.

### New API endpoint

Added:

```text
GET /api/remote/targets
```

It returns the parsed remote target registry.

### Capability registry update

Added:

```text
remote_target_registry_status
```

Updated notes for:

```text
remote_target_lookup
ssh_readonly_command
```

### Truth report update

Truth reports now write:

```text
memory/STARTUP_TRUTH_REPORT_VERSION_8.md
logs/truth_reports/*_truth_report_v8.md
```

### Tests

Added Version 8 tests for:

```text
remote target table parsing
unregistered remote target blocking with transcript
remote target registry capability visibility
```

## Verification Run

```text
python -m compileall app  -> passed
python -m pytest -q       -> 26 passed
python app/bootstrap.py   -> passed, 64 checks passed, 0 failed, 3 warnings
generate_truth_report     -> passed
```

## Still Not Finished

Still honestly not complete:

```text
No real OpenAI vector store configured until OPENAI_API_KEY exists.
No real RunPod API integration.
No real Porkbun/Google/Lemon Squeezy/PayPal/Hugging Face/IceDrive API control.
No automated safe restart workflow yet.
No scheduled indexing/health checks yet.
No support email workflow yet.
```

## Next Safe Step

Run the app, add your first real project path to `config/allowed_paths.yaml`, run the import wizard, then configure `memory/REMOTE_ACCESS_INDEX.md` with a test-only or training pod target before trying remote SSH.

