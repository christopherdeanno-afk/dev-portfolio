# Local Browser Interface

> **STATUS: WORKING HARDENED LOCAL DEVELOPMENT INTERFACE — NOT AN AUTHENTICATED PRODUCTION SERVER**

## DONE

- CRUD forms and list views
- Direct relationship selectors
- General and field attachment controls
- All-or-nothing scalar plus multi-file create/update operations
- Streamed multipart uploads into temporary files
- Chunked downloads
- Global and field preview-policy enforcement
- CSRF tokens, same-origin checks, Host validation, and security headers
- Loopback-only binding by default
- Explicit `allow_remote` danger override for reviewed development use

## LIMITS

- 200 records shown per list
- 1,000 relationship targets per selector
- no selector search or pagination
- browser upload caps of 64 MiB per file, 128 MiB per request, 20 files, and 1 MiB per text field
- no authentication, permissions, sessions, TLS, rate limiting, or production deployment layer
- no cloud storage, malware scanning, bulk actions, saved filters, or native desktop output

## NOT FINISHED

Do not expose this server to an untrusted network. CSRF/origin/host controls protect a local browser workflow; they do not identify or authorize users.
