# runpod_env/

This folder is the intended drop zone for real runtime configuration on a RunPod pod.

Copy:

```bash
cp runpod_env/backend.env.example runpod_env/backend.env
```

Then edit:

```bash
nano runpod_env/backend.env
```

Minimum real values for a live test:

```bash
OPENAI_API_KEY=replace_with_real_openai_key
JWT_SECRET=a-long-random-secret
AI_CHAT_BUDDY_BACKEND_BASE_URL=https://your-runpod-public-url/
```

Do not commit `runpod_env/backend.env`. It is ignored by `.gitignore`.

The Android app must be rebuilt with the real backend URL after the pod URL is known.
