# AI Iteration Workflow

The project is intended to improve through repeated AI passes before paid IDE or contractor debugging.

## Loop

1. Start with this source-only zip.
2. Ask ChatGPT to audit before changing code.
3. Apply one module or repair set at a time.
4. Recreate a source-only zip with `python3 scripts/create_source_zip.py`.
5. Pass the updated zip back for another review.
6. Only use paid IDE tokens once the scaffold is complete and consistent.
7. Hire a contractor only for final build/runtime bugs.

## Rules for AI passes

- Do not shrink the scaffold.
- Do not remove docs.
- Do not remove future routes.
- Do not pretend future services are configured.
- Keep future services labeled `STUB_ONLY`, `NOT_CONFIGURED`, or `NOT_IMPLEMENTED`.
- Prefer complete files over fragments.
- Update docs when code changes.
