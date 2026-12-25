# Requirements — Private Development Tools

- Never ship as customer runtime material.
- Generated navigation must remain deterministic and full-depth according to configuration.
- Documentation audit must fail nonzero on selected coherence errors rather than silently warning them away.
- Neither navigation nor documentation tooling may promote product/release claims.
- `test_navigation_integrity.py` default/`--full` must preserve complete relocation, root-label, navigation-contract tamper, generated-artifact tamper, refresh-repair, and final-verify coverage.
- Full regression must not reduce max depth, truncate trees, hide branches, sample managed folders, or weaken verify failures to improve runtime.
- `--fast` may be read-only verify preflight only and must explicitly state that full regression was not run.
- Long V4 subprocess phases must expose heartbeat/progress and final timings.
