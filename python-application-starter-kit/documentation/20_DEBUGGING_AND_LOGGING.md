# 20 — Debugging and Diagnostics

> **STATUS: DIAGNOSTICS WORK; STRUCTURED LOGGING PARTIAL**

Use:

```bash
python-app-kit health --config path/to/app_config.json
python-app-kit logic-path --config path/to/app_config.json
python-app-kit status
```

The CLI prints explicit errors and returns nonzero exit codes. The browser UI renders explicit error pages and logs HTTP requests to the console. A structured rotating-file logging system and interactive debugger subsystem are not implemented yet.
