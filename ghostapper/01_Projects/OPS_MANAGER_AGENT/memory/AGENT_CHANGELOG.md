# AGENT_CHANGELOG

No manager code changes recorded yet.

## ChatGPT Repair 1

Added retrieval/OpenAI/cost/terminal-hardening patch. See `PATCH_NOTS_CHATGPT_REPAIR_1.md`.

## 2026-05-02T04:09:15+00:00 Version 3

- Replaced OpenAI Chat Completions code path with Responses API.
- Added real SQLite-backed approval workflow and `/app/approvals` UI.
- Hardened Operator Mode so approval IDs must be real, approved, unexpired, and exact-command matched.
- Deepened self-checks for routes, directories, SQLite tables, gitignore safety, and tool-code evidence.
- Added regression tests for approval gate and Responses API usage.

## 2026-05-02 — Version 5

- Added editable state file save route for existing memory Markdown files.
- Added before-action snapshot tool and UI.
- Added session closeout tool and UI.
- Added external service state readers.
- Added remote target lookup.
- Added SSH read-only command foundation with target recording requirement and transcript saving.
- Added training pod inspection foundation.
- Updated capability registry and tests.
- Smoke result: compileall passed, pytest 14 passed, self-check SUCCESS.
