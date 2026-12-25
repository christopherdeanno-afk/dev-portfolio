# Browser Interface and Theme Customization

> **STATUS: WORKING LOCAL DEVELOPMENT UI — NOT AN AUTHENTICATED PRODUCTION WEB APPLICATION**

## DONE

The generated browser interface supports:

- record list, create, edit, and delete;
- direct relationship selectors;
- general and field attachment upload;
- attachment download, preview, replace, and delete;
- staged all-or-nothing scalar plus multi-file edits;
- streamed multipart uploads and chunked downloads;
- CSRF tokens, same-origin validation, Host validation, and security headers;
- loopback-only binding by default;
- configured themes embedded into the generated application.

Run it:

```bash
python -m python_application_starter_kit serve --config examples/personal_records_manager/app_config.json
```

## Browser file limits

The development server enforces independent browser limits:

- maximum file size: 64 MiB;
- maximum request body: 128 MiB;
- maximum uploaded files per request: 20;
- maximum text field: 1 MiB.

Application and field attachment limits still apply and may be lower. Browser streaming prevents whole-request buffering; it does not make unlimited uploads appropriate.

## Security boundary

State-changing requests require a valid server-generated CSRF token and accepted same-origin context. Unexpected Host and Origin values are rejected. These controls reduce local browser attack exposure.

They do **not** provide authentication, user accounts, permissions, sessions, rate limiting, TLS, or production deployment safety.

Non-loopback binding requires:

```bash
python -m python_application_starter_kit serve --config path/to/app_config.json --host 0.0.0.0 --allow-remote
```

# DANGER

`--allow-remote` exposes an unauthenticated development interface. Do not use it on an untrusted network.

## Theme customization

Theme configuration controls the generated CSS variables and layout choices already supported by the runtime. It does not create a visual theme editor.

## NOT FINISHED

- Authentication and authorization
- Production web framework integration
- Searchable/paginated relationship selectors
- Accessibility certification
- Rich component framework
- Visual page or theme builder
- Mobile/native UI
