# RunPod Deployment

Last updated: 2026-05-03

## Intent

Use an existing always-on RunPod pod with spare capacity to host the website and avoid adding another monthly hosting bill.

## Runtime proof status

Real RunPod runtime verification has been captured in `diagnostics/` with command outputs and curl checks.

## Verified working command in this pod

```bash
cd /root/Website_for_GhostApper/app-landing-site
export NVM_DIR="$HOME/.nvm"
. "$NVM_DIR/nvm.sh"
nvm use 22 >/dev/null
npm run preview -- --host 0.0.0.0
```

Observed internal port from this command: `4321`

Verified health/pages in this pass:

```bash
curl -I http://localhost:4321/
curl -I http://localhost:4321/privacy
curl -I http://localhost:4321/terms
curl -I http://localhost:4321/support
curl -I http://localhost:4321/contact
curl -I http://localhost:4321/blog
curl -I http://localhost:4321/news
curl -I http://localhost:4321/faq
curl -I http://localhost:4321/status
curl -I http://localhost:4321/account
curl -I http://localhost:4321/dashboard
curl -I http://localhost:4321/admin
curl -I http://localhost:4321/email-settings
```

## Scripted no-Docker fallback

If Docker is not available on the pod, run:

```bash
sh scripts/runpod_start_website.sh
```

The fallback path now runs `npm ci`, `npm run build`, and `npm run preview -- --host 0.0.0.0 --port 8080`.
The route `/healthz` is provided by `src/pages/healthz.ts`.

## Docker mode (currently not proven in this pod runtime)

Docker verification is `NOT_TESTED` in this specific pod runtime because `docker` is not installed.

When Docker is available:

```bash
docker build -t app-landing-site:local .
docker run --rm -p 8080:8080 app-landing-site:local
curl -I http://localhost:8080/healthz
```

## RunPod notes

- This project is a website container, not an email server.
- Domain email is not hosted by this container.
- If the pod restarts, confirm the public endpoint still works.
- Keep the container simple so the owner can hand it to contractors easily.

## Troubleshooting

See `docs/TROUBLESHOOTING.md`.
