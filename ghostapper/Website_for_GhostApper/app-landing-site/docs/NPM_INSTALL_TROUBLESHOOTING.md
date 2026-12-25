# NPM Install Troubleshooting

This project is source-code first. The zip should not include `node_modules/`.
A real machine, IDE, or RunPod pod must install npm packages before `astro check` or `astro build`.

## Normal commands

```bash
npm ci
npm run scaffold-check
npm run preflight
npm run check
npm run build
```

If `npm ci` complains that the lockfile is out of sync, run:

```bash
npm install
npm run build
```

## If npm shows E401 / auth errors

This usually means the machine has stale global npm login credentials, not that this project is private.

Try:

```bash
npm config get registry
npm config delete //registry.npmjs.org/:_authToken
npm logout
npm cache verify
npm ci
```

This project includes `.npmrc` with:

```text
registry=https://registry.npmjs.org/
always-auth=false
fund=false
audit=false
update-notifier=false
```

A contractor should not add private registry requirements unless there is a deliberate reason.

## Do not commit or zip

- `node_modules/`
- `.npmrc` files that contain tokens
- `.env`
- npm debug logs
