# Build Truth Report — v0.5.0 Architect Continuation Pass

Generated: 2026-05-03

## Real in this version

- Astro project scaffold exists with real source files, routes, layouts, components, docs, scripts, config, Docker files, and source-zip workflow.
- Live public routes exist and build:
  - `/`
  - `/privacy`
  - `/terms`
  - `/support`
  - `/contact`
- Future reserved routes exist and build:
  - `/blog`
  - `/news`
  - `/faq`
  - `/status`
  - `/account`
  - `/dashboard`
  - `/admin`
  - `/email-settings`
- Contact/support currently uses configured Gmail-style addresses in `src/content/site.yaml`.
- Email connector remains a documented future stub; no production email server is included.
- Ads provider remains a documented future stub; no ad script is loaded by default.
- RunPod deployment is documented and Docker files exist.
- Source-only zip workflow is documented and supported by `scripts/create_source_zip.py`.

## Added in this pass

- `.npmrc` to force public npm registry defaults and reduce stale auth problems.
- `scripts/preflight_static_inspect.py` for no-npm static checks.
- `docs/CHATGPT_BUILD_PASS_PROMPT.md` to instruct the next AI pass to build, not merely audit.
- `docs/NPM_INSTALL_TROUBLESHOOTING.md` for npm auth/install issues.
- Updated `package.json` scripts:
  - `npm run preflight`
  - stronger `npm run scaffold-check`
  - stronger `npm run validate`
- Updated `SCAFFOLD_MANIFEST.json`.
- Regenerated `FILE_TREE.txt`.

## Verified in this environment

The following checks completed successfully:

```bash
python3 scripts/check_config.py
python3 scripts/validate_routes.py
python3 scripts/verify_scaffold_integrity.py
python3 scripts/preflight_static_inspect.py
python3 scripts/generate_file_tree.py
npm run scaffold-check
npm ci --ignore-scripts
npm run check
npm run build
```

`npm run build` generated 13 static pages successfully.

## Local Docker verification in this environment (2026-05-03)

The following Docker sequence was executed successfully in this environment:

```bash
docker build -t app-landing-site:local .
docker run --rm -d --name app-landing-site-test -p 8080:8080 app-landing-site:local
sleep 3
curl -i http://localhost:8080/healthz
curl -I http://localhost:8080/
docker logs app-landing-site-test
docker stop app-landing-site-test
```

Observed results:
- `/healthz` returned `HTTP/1.1 200 OK` with body `ok`.
- `/` returned `HTTP/1.1 200 OK`.
- nginx startup logs were present and clean.
- Container stopped cleanly.

## Note about npm auth

An initial `npm install` attempt returned an npm `E401` stale-auth style error. After adding `.npmrc`, `npm ci --ignore-scripts` succeeded and the Astro checks/build succeeded. See `docs/NPM_INSTALL_TROUBLESHOOTING.md`.

## Latest RunPod Runtime Verification Pass

Version:
`v6-runpod-tested` (`package.json` version `0.5.0`)

Date:
`2026-05-03T17:55:00Z` (UTC)

Environment:
- RunPod pod reference: `Manager_App` (`lj0rb5vyfiuq2w`)
- Runtime OS: Ubuntu 22.04.5 LTS
- Node: `v22.22.2`
- npm: `10.9.7`
- Internal preview port: `4321`

Commands run:
- `node --version`
- `npm --version`
- `npm ci`
- `npm run scaffold-check`
- `npm run check`
- `npm run build`
- `npm run preview -- --host 0.0.0.0`
- `curl -I http://localhost:4321/`
- `curl -I http://localhost:4321/privacy`
- `curl -I http://localhost:4321/terms`
- `curl -I http://localhost:4321/support`
- `curl -I http://localhost:4321/contact`
- `curl -I http://localhost:4321/blog`
- `curl -I http://localhost:4321/news`
- `curl -I http://localhost:4321/faq`
- `curl -I http://localhost:4321/status`
- `curl -I http://localhost:4321/account`
- `curl -I http://localhost:4321/dashboard`
- `curl -I http://localhost:4321/admin`
- `curl -I http://localhost:4321/email-settings`
- `ps aux | grep node`
- `df -h`
- `free -h`

Commands not run:
- `docker build -t app-landing-site:local .`
- `docker run --rm -p 8080:8080 app-landing-site:local`

Passed:
- `npm ci`
- `npm run scaffold-check`
- `npm run check`
- `npm run build`
- `npm run preview -- --host 0.0.0.0`
- homepage `curl -I`
- all expected route `curl -I` checks

Failed:
- none

Not tested:
- Docker build/run verification (`docker` not available in this pod runtime)

Routes passed:
- `/`
- `/privacy`
- `/terms`
- `/support`
- `/contact`
- `/blog`
- `/news`
- `/faq`
- `/status`
- `/account`
- `/dashboard`
- `/admin`
- `/email-settings`

Routes failed:
- none

Known stubs:
- email connector
- ads provider
- contact storage
- blog expansion
- admin dashboard
- account dashboard
- status service
- future domain email

Restart command:
```bash
cd /root/Website_for_GhostApper/app-landing-site && export NVM_DIR="$HOME/.nvm" && . "$NVM_DIR/nvm.sh" && nvm use 22 >/dev/null && npm run preview -- --host 0.0.0.0
```

Next exact action:
Install Docker in this pod runtime (or switch to a Docker-capable pod image), then run Docker build/run verification and update diagnostics.

## Next command for ChatGPT / IDE / RunPod

```bash
npm ci
npm run validate
```

Then test the Docker build on the target RunPod/IDE machine.
