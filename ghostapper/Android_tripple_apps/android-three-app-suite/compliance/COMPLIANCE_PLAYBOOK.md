# Compliance Playbook

## Purpose

Provide a repeatable compliance workflow any human or AI can execute from any folder.

## Golden rule: doc-sync on every change

Every implementation action requires same-session doc updates.

Required doc updates per action:

- WORKFLOW.md: mark the exact step reached
- CHECKLIST.md: mark complete/incomplete items
- EVIDENCE_LOG.md: add date, owner, evidence
- CHANGELOG.md: append what changed
- STATUS_DASHBOARD.md: update module status

If implementation changed but docs were not updated, task is incomplete.

## Execution sequence

1. identify module
2. read module START_HERE.md
3. read module BREADCRUMB.md
4. run module WORKFLOW.md end-to-end
5. gather proof artifacts
6. update all required docs
7. update root dashboard
8. hand off with HANDOFF.md notes

## Evidence standard

Evidence should include at least one of:

- source file path + line context
- API endpoint and response sample
- screenshot reference path
- command output path
- policy URL and timestamp verified

