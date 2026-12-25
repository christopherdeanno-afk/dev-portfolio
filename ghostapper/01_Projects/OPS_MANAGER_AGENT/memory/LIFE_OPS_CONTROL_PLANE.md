# LIFE_OPS_CONTROL_PLANE

Last updated: 2026-05-02

Purpose: one-page operational map for critical online services, access paths, secret locations, and recovery playbooks.

| Service | Primary login URL | Username/email location | Secret location | State file | Recovery playbook | Last verified |
|---|---|---|---|---|---|---|
| OpenAI | https://platform.openai.com/ | config/local_auth.env (`OPS_MANAGER_USERNAME` if used) | config/local_auth.env / human_secrets_dropbox/openai.txt (`OPENAI_API_KEY`) | memory/OPENAI_SDK_STATE.md | playbooks/find_lost_key_or_token.md | 2026-05-02 |
| RunPod | https://www.runpod.io/console/pods | memory/ACCOUNT_INDEX.md | human_secrets_dropbox/runpod.txt | memory/RUNPOD_STATE.md | playbooks/restart_runpod_app.md | 2026-05-02 |
| GitHub | https://github.com/ | memory/ACCOUNT_INDEX.md | local SSH key `~/.ssh/id_ed25519` and/or PAT in secure local storage | memory/GIT_REALITY_MAP.md | playbooks/update_github_repo.md | 2026-05-02 |
| Hugging Face | https://huggingface.co/settings/tokens | memory/ACCOUNT_INDEX.md | human_secrets_dropbox/huggingface.txt | memory/HUGGINGFACE_STATE.md | playbooks/upload_model_to_huggingface.md | 2026-05-02 |
| Porkbun | https://porkbun.com/account | memory/ACCOUNT_INDEX.md | human_secrets_dropbox/porkbun.txt | memory/PORKBUN_DNS_STATE.md | playbooks/update_porkbun_dns.md | 2026-05-02 |
| Lemon Squeezy | https://app.lemonsqueezy.com/ | memory/ACCOUNT_INDEX.md | human_secrets_dropbox/lemon_squeezy.txt | memory/BILLING_STATE.md | playbooks/verify_lemon_squeezy_webhook.md | 2026-05-02 |
| Google Workspace | https://admin.google.com/ | memory/ACCOUNT_INDEX.md | human_secrets_dropbox/google_workspace.txt | memory/GOOGLE_WORKSPACE_EMAIL_STATE.md | playbooks/configure_google_workspace_email.md | 2026-05-02 |
| PayPal | https://www.paypal.com/signin | memory/ACCOUNT_INDEX.md | human_secrets_dropbox/paypal.txt | memory/BILLING_STATE.md | playbooks/handle_support_email.md | 2026-05-02 |
| IceDrive | https://www.icedrive.net/ | memory/ACCOUNT_INDEX.md | human_secrets_dropbox/icedrive.txt | memory/ICEDRIVE_BACKUP_STATE.md | playbooks/restore_from_icedrive_backup.md | 2026-05-02 |
| Android app release ops | Google Play Console | memory/ACCOUNT_INDEX.md | stored locally (not in git) | memory/ANDROID_APP_STATE.md | playbooks/check_app_health.md | 2026-05-02 |

## Notes

- Raw secrets are allowed on local secure machine and pod runtime env, but must stay out of GitHub.
- Use `/app/secrets` -> "Reveal one secret value" for authenticated lookup when memory fails.
- Keep this file current whenever account URLs, credential locations, or owners change.
