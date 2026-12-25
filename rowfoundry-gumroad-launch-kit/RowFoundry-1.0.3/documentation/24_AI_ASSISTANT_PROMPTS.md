# 24 — AI Assistant Prompts

> **STATUS: WORKING GUIDANCE**

Give an AI the complete project ZIP and instruct it to read `START_HERE.md`, `CURRENT_STATE.md`, `TODO.md`, and `CONTINUE_WORK.md` before editing.

Recommended prompt:

> Inspect the repository and run the existing tests before changing code. Do not claim placeholder feature flags are implemented. Add one complete vertical slice, add failure tests, update CURRENT_STATE.md/TODO.md/WORK_LOG.md, and return a clean ZIP plus SHA-256.

For a custom app, provide the desired entities, fields, required values, choices, and relationships. Ask the AI to edit `app_config.json`, validate it, generate the project, and demonstrate CRUD commands.
