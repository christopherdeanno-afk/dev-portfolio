# Account and Dashboard Stub

Status: NOT_IMPLEMENTED

## Current MVP behavior

The `/account` and `/dashboard` routes exist only as safe reserved pages. There is no login system, session handling, customer database, billing portal, subscription view, or account recovery in this website seed.

## Future intended behavior

Account/dashboard support should only be added after the real app backend has account functionality and the privacy/terms pages have been updated to match the actual data flows.

## Possible future env vars

```env
AUTH_SECRET=replace_only_when_real_auth_exists
SESSION_STORAGE_PATH=./data/sessions.sqlite
```

Do not add these secrets to a shared zip.

## Contractor instructions

- Do not add fake login forms.
- Do not store passwords inside this Astro static website.
- Do not enable navigation until authentication and access-control tests exist.
- Keep `/admin` separate from normal user dashboard logic.

## Tests to add

- Verify reserved account/dashboard pages render.
- Future: verify unauthenticated users cannot access real dashboard content.
- Future: verify session expiration and logout behavior if authentication is added.
