# Owner management guide

## Drop in your OpenAI key on RunPod

SSH into the pod from the repo root:

```bash
cp runpod_env/backend.env.example runpod_env/backend.env
nano runpod_env/backend.env
```

Set:

```bash
OPENAI_API_KEY=replace_with_real_openai_key
JWT_SECRET=make-this-long-and-random
RUNPOD_PUBLIC_URL=https://your-runpod-url/
AI_CHAT_BUDDY_BACKEND_BASE_URL=https://your-runpod-url/
```

Then:

```bash
scripts/pod_control.sh
```

Choose self-check, then start backend.

## Drop in your personal ad links

Copy:

```bash
cp config/ad_config.example.json config/ad_config.json
nano config/ad_config.json
```

Set `active`, `title`, `image_url`, and `click_url`.

## Drop in AdMob IDs

Set these in `runpod_env/backend.env` for docs/state and in Gradle properties or env for Android build:

```bash
AI_CHAT_BUDDY_ADMOB_APP_ID=ca-app-pub-xxxxxxxxxxxxxxxx~yyyyyyyyyyyy
AI_CHAT_BUDDY_ADMOB_BANNER_AD_UNIT_ID=ca-app-pub-xxxxxxxxxxxxxxxx/yyyyyyyyyyyy
```

## Build Android on pod

```bash
scripts/runpod_build_android.sh
```

If the pod has no Android SDK/Gradle wrapper, install those first or use Android Studio.

## Collect support bundle

```bash
scripts/export_state_bundle.sh
```

This creates a state/log bundle you can send to a developer without sending secrets.
