# STARTUP_TRUTH_REPORT_VERSION_9

Generated: 2026-05-02T10:17:02-04:00
Trigger: pytest

## Verdict

This repository is a runnable scaffold/control-center base. It is not a fully configured live-ops system until real paths, credentials, and remote targets are added and self-checks pass in the target environment.

## Capability Status Counts

{
  "READ_ONLY": 32,
  "ACTIVE": 14,
  "APPROVAL_REQUIRED": 5,
  "NOT_CONFIGURED": 3,
  "NOT_IMPLEMENTED": 6
}

## What Is Real

- FastAPI app structure exists.
- Login/session UI exists.
- Visible memory files exist.
- Tool registry exists.
- Self-checks exist.
- Import scan exists with allowed-path enforcement.
- Terminal/operator mode exists with approval gate and mandatory transcripts.
- Before-action snapshots are automatically created for approved non-read-only terminal commands.
- Local retrieval and state-file answering exist.
- Backup/export function exists.
- OpenAI SDK inspection, Responses API wrapper, cost logging, and vector store paths exist but require configuration and optional approval for live tests.
- Secret dropbox env-writer exists and requires exact approval before writing env files.
- Git prepare-commit and prepare-push reports exist and do not run write commands.
- Backup restore report exists and does not restore files automatically.
- Remote target registry parsing exists. Remote SSH only attempts configured, parseable REMOTE_ACCESS_INDEX.md targets and blocked attempts save transcripts.

## What Is Not Ready / Needs Configuration

- openai_operational_answer
- openai_vector_store_status
- sync_memory_to_openai_vector_store
- read_remote_logs
- prepare_safe_restart
- approved_remote_command_runner
- scheduled_indexing
- scheduled_health_check
- support_email_workflow

## Approval-Required Tools

- openai_live_api_test
- approved_write_env_from_dropbox
- approved_terminal_command_runner
- ssh_readonly_command
- inspect_training_pod

## Core Memory Check

Missing core files: none

## SQLite Check

SQLite path: /home/deanno/Desktop/current apps/OPS_MANAGER_AGENT_version_9/OPS_MANAGER_AGENT/sqlite/ops_manager.db
SQLite exists: True

Table row counts:

```json
{
  "documents": 0,
  "update_packets": 0,
  "tool_runs": 0,
  "terminal_sessions": 0,
  "approvals": 59
}
```

## Next Safe Step

Run `python app/bootstrap.py`, then open the app and run an initial import scan on an allowed project path. Add real external service credentials only through config/dropbox workflows, not by hardcoding them.
