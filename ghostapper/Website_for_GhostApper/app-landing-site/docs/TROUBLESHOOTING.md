# Troubleshooting

## npm install fails

- Confirm Node.js is v22.12.0 or newer.
- Delete `node_modules` and retry.
- If `package-lock.json` is stale, regenerate it with `npm install`.

## Build fails on config

Run:

```bash
python3 scripts/check_config.py
python3 scripts/validate_routes.py
```

## Docker page does not load

- Confirm port `8080` is exposed.
- Check `docker logs app-landing-site`.
- Open `/healthz`.

## Docker build fails with `python3: not found`

- Cause: `npm run self-check` runs Python scripts during image build.
- Fix: ensure the Docker build stage installs Python:
  - `RUN apk add --no-cache python3`
- Then rebuild:

```bash
docker build -t app-landing-site:local .
```

## Contact form does not send

Expected. Contact form backend is STUB_ONLY in MVP.
