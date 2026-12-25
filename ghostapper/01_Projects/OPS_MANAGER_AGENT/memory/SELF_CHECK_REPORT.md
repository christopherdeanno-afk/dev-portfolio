# SELF_CHECK_REPORT

Timestamp: 2026-05-02T09:35:56-04:00
Trigger: post-life-ops-intake

Overall status: SUCCESS

## Passed checks
- SQLite opens correctly
- SQLite required tables exist
- memory/ exists
- playbooks/ exists
- update_packets/inbox/ exists
- update_packets/processed/ exists
- update_packets/rejected/ exists
- human_secrets_dropbox/ exists
- indexes/ exists
- sqlite/ exists
- backups/visible_backups/ exists
- backups/exports/ exists
- logs/self_checks/ exists
- logs/errors/ exists
- logs/terminal_transcripts/ exists
- logs/tool_runs/ exists
- logs/closeouts/ exists
- logs/cost/ exists
- logs/pre_action_snapshots/ exists
- logs/conflicts/ exists
- logs/vector_store/ exists
- config/ exists
- logs/remote/ exists
- logs/import_scans/ exists
- logs/truth_reports/ exists
- memory/CURRENT_STATE.md exists
- memory/PROJECT_INDEX.md exists
- memory/ACCOUNT_INDEX.md exists
- memory/ENVIRONMENT_INDEX.md exists
- memory/SECRET_LOCATIONS.md exists
- memory/OPERATIONAL_ASSETS.md exists
- memory/GIT_REALITY_MAP.md exists
- memory/RUNPOD_STATE.md exists
- memory/REMOTE_ACCESS_INDEX.md exists
- memory/MODEL_TRAINING_STATE.md exists
- memory/PORKBUN_DNS_STATE.md exists
- memory/GOOGLE_WORKSPACE_EMAIL_STATE.md exists
- memory/GOOGLE_PLAY_STATE.md exists
- memory/BILLING_STATE.md exists
- memory/HUGGINGFACE_STATE.md exists
- memory/ICEDRIVE_BACKUP_STATE.md exists
- memory/ANDROID_APP_STATE.md exists
- memory/AGENT_HOSTING_STATE.md exists
- memory/AGENT_CAPABILITIES.md exists
- memory/AGENT_TOOL_REGISTRY.md exists
- memory/AGENT_CODE_INDEX.md exists
- memory/AGENT_LIMITATIONS.md exists
- memory/AGENT_CHANGELOG.md exists
- memory/TERMINAL_SESSIONS.md exists
- memory/SELF_CHECK_REPORT.md exists
- memory/CONFLICTS.md exists
- memory/UNKNOWN_ITEMS.md exists
- memory/COST_USAGE.md exists
- memory/SESSION_CLOSEOUTS.md exists
- memory/BEFORE_ACTION_SNAPSHOTS.md exists
- memory/ERROR_LOG.md exists
- memory/LAST_ACTION_LOG.md exists
- memory/NEXT_ACTION.md exists
- memory/DO_NOT_TOUCH.md exists
- memory/DECISIONS.md exists
- memory/OPENAI_SDK_STATE.md exists
- memory/LIFE_OPS_CONTROL_PLANE.md exists
- .gitignore secret safety rules present
- OPENAI_API_KEY present from environment or config/local_auth.env
- OpenAI SDK Responses and Embeddings surfaces present
- Every required UI module route has a visible route home
- No active tool is registered without code evidence
- Tool registry and code index refreshed

## Failed checks

## Warnings
- SESSION_SECRET missing or using development fallback
- Visible NOT_IMPLEMENTED tools: 6

## Capabilities changed
- Registry refreshed from app.agent.tool_registry.TOOLS.

## Log paths
- memory/SELF_CHECK_REPORT.md
- memory/LAST_ACTION_LOG.md
- logs/self_checks/

## Next safe diagnostic step
Fix failed checks first. If only warnings exist, import the first project folder or configure OpenAI/API secrets.
