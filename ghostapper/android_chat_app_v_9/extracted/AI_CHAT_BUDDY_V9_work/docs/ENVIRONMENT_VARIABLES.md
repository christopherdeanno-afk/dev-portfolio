# Environment Variables
OPENAI_API_KEY backend only. JWT_SECRET required. DATABASE_URL optional. ADMOB IDs belong in Android/Play config. Billing verification requires future Google service config.

## V3 privacy flags

- `ALLOW_SERVER_CHAT_STORAGE=false` — default. Keeps raw chat messages off backend persistence.
- `LOG_RAW_CHAT=false` — default. Keeps logs redacted.
