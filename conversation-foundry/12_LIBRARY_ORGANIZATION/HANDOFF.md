# Library Organization Handoff

Executable ownership: `51_PRODUCT_SOURCE/src/conversation_foundry/organization.py` with relational integration in `search.py` and CLI commands in `cli.py`.

Do not tie organization to `import_id`. Exact re-import persistence is a tested invariant and should remain protected by integration tests.
