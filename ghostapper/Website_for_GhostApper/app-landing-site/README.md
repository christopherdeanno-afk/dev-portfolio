# AI Chat Buddy App Landing Site

This is a real, runnable, source-code-first Astro static website package for a pre-launch Android app landing page.

It is designed for:

- Google Play support links
- Privacy, terms, support, and contact pages
- Existing always-on RunPod pod deployment
- Dockerized static hosting through nginx
- Source-only zip handoff to AI tools or contractors
- Future feature stubs that are honest about what is not implemented yet

This is not a production email server, hosted CMS, hosted database, or paid hosting scaffold.

## Current real behavior

The site builds as a static Astro project and renders these live pages:

- `/`
- `/privacy`
- `/terms`
- `/support`
- `/contact`

The site also renders safe reserved pages for future expansion:

- `/blog`
- `/news`
- `/faq`
- `/status`
- `/account`
- `/dashboard`
- `/admin`
- `/email-settings`

Only enabled navigation entries from `src/content/site.yaml` appear in the header.

## Current support/email behavior

For this version, support and contact use the configured Gmail address in:

- `src/content/site.yaml`
- `.env.example`

The email connector is intentionally `STUB_ONLY`.

Do not claim domain email, SMTP, IMAP, or automated email sending works until real provider code, credentials, docs, and tests are added.

## Local install and build

```bash
npm install
npm run validate
```

Useful individual commands:

```bash
npm run dev
npm run check
npm run build
npm run preview
npm run scaffold-check
```

## Docker / RunPod local-style run

```bash
docker compose up --build
```

Open:

```txt
http://localhost:8080
http://localhost:8080/healthz
```

## Key content files

- `src/content/site.yaml` — main site copy, contact/support Gmail, navigation, launch readiness copy, ad labels
- `src/content/legal.yaml` — privacy, terms, and support page sections
- `src/content/placeholder_blog_posts.yaml` — future blog/news sample content only
- `src/lib/futureFeatureRegistry.ts` — central registry of future feature status and contractor notes

## Source-only zip workflow

Include these in source zips:

- `src/`
- `docs/`
- `scripts/`
- `config/`
- `public/`
- `tests/`
- `package.json`
- `package-lock.json`
- `Dockerfile`
- `docker-compose.yml`
- `nginx.conf`
- `README.md`
- `.env.example`

Exclude these from source zips:

- `node_modules/`
- `dist/`
- `.astro/`
- `.vite/`
- `coverage/`
- `logs/`
- `.env`
- large assets
- database dumps unless intentionally shared

The helper script creates a source-only zip:

```bash
npm run source-zip
```

## Contractor rule

Do not delete docs, scripts, stubs, future routes, or config examples just because they are not active yet. Future services should stay visible, documented, and honestly marked as `STUB_ONLY`, `NOT_CONFIGURED`, or `NOT_IMPLEMENTED` until they are real.
