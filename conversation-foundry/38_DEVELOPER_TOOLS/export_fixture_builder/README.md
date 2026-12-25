# Export Fixture Builder

Status: **ACTIVE PRIVATE DEVELOPMENT TOOLING — DO NOT SHIP**

`chatgpt_export_probe.py` exists to let development inspect very large conversation exports without uploading or materializing the complete `conversations.json` array in memory.

Accepted source containers:

- raw JSON file containing a top-level array of objects;
- ZIP containing exactly one member whose basename is `conversations.json`.

Commands:

```bash
python3 38_DEVELOPER_TOOLS/export_fixture_builder/chatgpt_export_probe.py profile \
  --source /path/to/export.zip \
  --output /path/to/profile.json
```

The profile intentionally omits known title, conversation-ID, message-ID, and message-text values. It retains schema keys and provider-controlled enum values such as roles/content types. **It is not privacy-certified; review before sharing.**

```bash
python3 38_DEVELOPER_TOOLS/export_fixture_builder/chatgpt_export_probe.py extract \
  --source /path/to/export.zip \
  --output /path/to/sample.json \
  --index 0 --index 123
```

Exact extraction preserves selected decoded JSON record values after decode/re-encode. It does not preserve original byte whitespace/formatting. Exact samples retain private conversation data and must be reviewed before sharing.

This tool is development infrastructure, not customer runtime.
