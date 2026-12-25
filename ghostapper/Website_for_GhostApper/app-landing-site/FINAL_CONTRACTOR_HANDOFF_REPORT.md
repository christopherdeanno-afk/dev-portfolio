# Final Contractor Handoff Report

## What this package is

A working Astro static landing website for a pre-launch Android app. It includes Google Play support-link pages, Docker/nginx deployment files, source-zip workflow docs, and documented future-feature stubs.

## What to do first

Run:

```bash
npm install
npm run validate
```

Then run Docker sanity:

```bash
docker compose up --build
```

Open:

```txt
http://localhost:8080
http://localhost:8080/healthz
```

## Do not remove

Do not remove any of these just because they are currently stubs:

- `docs/`
- `scripts/`
- `config/`
- `tests/`
- future routes under `src/pages/`
- `src/lib/*.stub.ts`
- `src/lib/futureFeatureRegistry.ts`
- top-level handoff reports

## Main files to edit for launch copy

- `src/content/site.yaml`
- `src/content/legal.yaml`
- `.env.example`
- `public/site.webmanifest`

## Email rule

The current support path is Gmail mailto links. Do not pretend SMTP, IMAP, domain email, or contact-form delivery works. Implement those only after provider details exist and update docs/tests at the same time.

## Current verified commands

```bash
npm run check
npm run build
npm run scaffold-check
```

All passed in the build pass that created this version.
