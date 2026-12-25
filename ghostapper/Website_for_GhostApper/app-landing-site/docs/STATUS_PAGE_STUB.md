# Status Page Stub

Status: STUB_ONLY

## Current MVP behavior

The `/status` route exists and renders safely. It does not perform live uptime checks and does not claim production monitoring.

## Future intended behavior

A later contractor may connect this page to a local JSON status file, the app backend health endpoint, or a manually maintained status config.

## Possible future env vars

```env
STATUS_SOURCE_PATH=./data/status.json
APP_BACKEND_HEALTH_URL=https://your-backend.example.com/health
```

These are future-only examples. They are not active in the current MVP.

## Contractor instructions

- Do not claim live monitoring unless the code really checks health.
- Keep the fallback state honest when status data is missing.
- Add tests for healthy, degraded, offline, and missing-data states.
