# 12 — Custom Actions and Hooks

> **STATUS: NOT IMPLEMENTED**

No hook runner or custom-action contract exists. There is no safe event API for before-create, after-create, before-update, background jobs, or command execution.

Do not place arbitrary Python paths in configuration and assume they will run. A future implementation needs explicit signatures, failure policy, transaction behavior, allowlists, and tests.
