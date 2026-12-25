# STARTUP_TRUTH_REPORT_VERSION_4

Generated: 2026-05-02

## Verification

- `python -m compileall app`: PASSED
- `python -m pytest -q`: PASSED, 10 tests
- `python app/bootstrap.py`: PASSED

## Real in this version

- FastAPI app scaffold
- Login/session auth scaffold
- Visible memory files
- Self-check reports
- Capability registry
- Update packet intake
- Import scan
- Local indexing metadata
- Source-required local retrieval
- Staleness warning extraction
- Conservative conflict detection
- Optional OpenAI Responses API answering
- Optional OpenAI vector store sync
- Cost logging hooks
- Operator terminal with risk classification/approval gate/transcripts
- Backup export
- Error logs
- Tests for core laws

## NOT_CONFIGURED until real config exists

- OpenAI Responses API answering
- OpenAI vector store sync
- Any real external service requiring credentials

## NOT_IMPLEMENTED / not real yet

- RunPod SSH/API remote control
- Porkbun DNS changes
- Google Workspace changes
- Google Play changes
- Lemon Squeezy / PayPal controls
- Hugging Face model controls
- IceDrive controls
- Approved remote command runner
- Scheduled health checks
- Support email workflow

## Main caution

The local terminal runner still uses shell execution internally. It has risk classification and approval gates, but it should be further hardened before production operator use.

## Next safe step

Open this version in the IDE, run the same three verification commands, then test the UI routes locally.
