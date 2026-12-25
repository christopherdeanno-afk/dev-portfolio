# Vault Layout

Human-facing major areas:

```text
Foundry_Vault/
├── Inbox/
├── Conversations/
├── Files/
├── Extracted_Content/
├── Projects/
├── Tags/
├── Exports/
├── Backups/
├── External_Locations/
└── System/
```

Conversation provider `Library/` Markdown views and `_INDEX.json` are regenerable. Managed `Files/` bytes are owned local copies and are integrity-checked by SHA-256. External/cloud references are represented separately and must not be mistaken for locally owned bytes.
