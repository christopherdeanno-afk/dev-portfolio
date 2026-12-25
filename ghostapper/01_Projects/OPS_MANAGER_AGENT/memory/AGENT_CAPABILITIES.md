# AGENT_CAPABILITIES

Last updated: 2026-05-02T09:35:56-04:00

| Capability | Status | Source |
|---|---|---|
| answer_capability_question | READ_ONLY | app/agent/orchestrator.py |
| append_action_log | ACTIVE | app/tools/state_files.py |
| approval_gate | ACTIVE | app/tools/approvals.py |
| approved_remote_command_runner | NOT_IMPLEMENTED | not implemented |
| approved_terminal_command_runner | APPROVAL_REQUIRED | app/tools/terminal.py |
| approved_write_env_from_dropbox | APPROVAL_REQUIRED | app/tools/env_writer.py |
| billing_asset_reader | READ_ONLY | app/tools/external_state.py |
| check_app_health_url | READ_ONLY | app/tools/health.py |
| cost_tracking | ACTIVE | app/ai/openai_client.py |
| create_before_action_snapshot | ACTIVE | app/tools/session_records.py |
| detect_conflicts_from_blocks | READ_ONLY | app/agent/conflicts.py |
| embeddings_smoke_check | READ_ONLY | app/ai/sdk_layer.py |
| generate_truth_report | ACTIVE | app/tools/truth_report.py |
| git_log_summary | READ_ONLY | app/tools/git_tools.py |
| git_remote_summary | READ_ONLY | app/tools/git_tools.py |
| git_secret_scan | READ_ONLY | app/tools/secrets.py |
| git_status_plain_english | READ_ONLY | app/tools/git_tools.py |
| github_repo_state_reader | READ_ONLY | app/tools/external_state.py |
| google_play_state_reader | READ_ONLY | app/tools/external_state.py |
| google_workspace_state_reader | READ_ONLY | app/tools/external_state.py |
| huggingface_model_reader | READ_ONLY | app/tools/external_state.py |
| icedrive_backup_reader | READ_ONLY | app/tools/external_state.py |
| index_file | ACTIVE | app/indexing/indexer.py |
| index_folder | ACTIVE | app/indexing/indexer.py |
| index_freshness_report | READ_ONLY | app/agent/retrieval.py |
| ingest_life_ops_note | ACTIVE | app/tools/life_ops_intake.py |
| ingest_update_packet | ACTIVE | app/tools/update_packets.py |
| inspect_openai_sdk | READ_ONLY | app/ai/sdk_layer.py |
| inspect_training_pod | APPROVAL_REQUIRED | app/tools/remote.py |
| list_files | READ_ONLY | app/tools/filesystem.py |
| make_visible_backup | ACTIVE | app/tools/backups.py |
| openai_live_api_test | APPROVAL_REQUIRED | app/ai/sdk_layer.py |
| openai_operational_answer | NOT_CONFIGURED | app/ai/openai_client.py |
| openai_sdk_state_reader | READ_ONLY | app/tools/external_state.py |
| openai_vector_store_status | NOT_CONFIGURED | app/ai/vector_store.py |
| porkbun_dns_reader | READ_ONLY | app/tools/external_state.py |
| prepare_commit | READ_ONLY | app/tools/git_tools.py |
| prepare_push | READ_ONLY | app/tools/git_tools.py |
| prepare_safe_restart | NOT_IMPLEMENTED | not implemented |
| read_file | READ_ONLY | app/tools/filesystem.py |
| read_remote_logs | NOT_IMPLEMENTED | not implemented |
| remote_target_lookup | READ_ONLY | app/tools/external_state.py |
| remote_target_registry_status | READ_ONLY | app/tools/remote.py |
| restore_backup_report | READ_ONLY | app/tools/backups.py |
| retrieve_sources | READ_ONLY | app/agent/retrieval.py |
| reveal_secret_from_dropbox | READ_ONLY | app/tools/env_writer.py |
| runpod_state_reader | READ_ONLY | app/tools/external_state.py |
| scan_gitignore_for_secret_safety | READ_ONLY | app/tools/secrets.py |
| scan_project_for_assets | READ_ONLY | app/tools/import_scan.py |
| scan_secret_dropbox_variables | READ_ONLY | app/tools/env_writer.py |
| scheduled_health_check | NOT_IMPLEMENTED | not implemented |
| scheduled_indexing | NOT_IMPLEMENTED | not implemented |
| search_files | READ_ONLY | app/tools/filesystem.py |
| self_scan_agent_code | ACTIVE | app/tools/self_check.py |
| ssh_readonly_command | APPROVAL_REQUIRED | app/tools/remote.py |
| support_email_workflow | NOT_IMPLEMENTED | not implemented |
| sync_memory_to_openai_vector_store | NOT_CONFIGURED | app/ai/vector_store.py |
| update_next_action | ACTIVE | app/tools/state_files.py |
| write_session_closeout | ACTIVE | app/tools/session_records.py |
| write_state_file | ACTIVE | app/tools/state_files.py |
