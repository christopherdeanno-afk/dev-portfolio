# Source Zip Workflow

This project is designed to be passed between the user, ChatGPT, an IDE, RunPod, and a contractor as a **source-only zip**.

## Include in AI/contractor zips

- `src/`
- `docs/`
- `scripts/`
- `config/`
- `public/` lightweight placeholders only
- `README.md`
- `ROADMAP.md`
- `TODO.md`
- `FILE_TREE.txt`
- `SCAFFOLD_MANIFEST.json`
- `package.json`
- `package-lock.json`
- `Dockerfile`
- `docker-compose.yml`
- `.env.example`

## Exclude from AI/contractor zips

- `node_modules/`
- `dist/`
- `.astro/`
- `.vite/`
- `coverage/`
- `logs/`
- `.env`
- `*.zip`
- large images/videos
- database files unless intentionally shared

## Reason

The user does not need to personally manage GitHub. The IDE may handle source control. The source zip keeps the project small enough for AI review and cheap contractor handoff.
