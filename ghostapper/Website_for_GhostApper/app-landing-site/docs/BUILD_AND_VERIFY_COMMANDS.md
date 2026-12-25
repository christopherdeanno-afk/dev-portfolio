# Build and Verify Commands

Run these from the project root.

## Python scaffold checks

```bash
python3 scripts/check_config.py
python3 scripts/validate_routes.py
python3 scripts/verify_scaffold_integrity.py
python3 scripts/preflight_static_inspect.py
python3 scripts/generate_file_tree.py
```

## Node/Astro checks

```bash
npm ci
npm run scaffold-check
npm run preflight
npm run check
npm run build
npm run preview -- --host 0.0.0.0
```

## Source zip creation

```bash
python3 scripts/create_source_zip.py
```

## Docker

```bash
docker build -t app-landing-site:local .
docker run --rm -d --name app-landing-site-test -p 8080:8080 app-landing-site:local
sleep 3
curl -i http://localhost:8080/healthz
curl -I http://localhost:8080/
docker logs app-landing-site-test
docker stop app-landing-site-test
```

Then open the exposed RunPod/localhost URL.

## NPM auth trouble

If npm returns `E401`, read `docs/NPM_INSTALL_TROUBLESHOOTING.md`. This usually means stale machine-level npm credentials, not a project code problem.
