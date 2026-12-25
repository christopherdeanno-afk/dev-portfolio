# Upwork Job Post: Test Launch AI Chat Buddy

## Title

Deploy and Test Launch Existing Android + RunPod AI Chat App

## Description

I have an existing Android + FastAPI backend project for an app called **AI Chat Buddy**. This is not a from-scratch build. I need you to inspect the repo, fix anything broken or disconnected, deploy the backend on your own RunPod/test pod account, build the Android app pointed at that pod, prove the full app works end-to-end, and return the cleaned project zip.

Required live test flow:

```text
Android app -> RunPod-hosted backend -> OpenAI API -> backend -> Android app
```

The OpenAI key must exist only in backend environment variables, never inside Android.

## Budget

Fixed price: $75

Completion reimbursement/bonus: $10 after successful handoff to help cover reasonable OpenAI/RunPod testing cost.

## You must use your own test accounts

- Use your own OpenAI API key for testing.
- Use your own RunPod account or equivalent Linux pod/server environment.
- Do not ask for my OpenAI key.
- Do not ask for my RunPod login.
- Do not commit secrets.
- After handoff, I will replace your test values with mine.

## Required outcome

- Backend runs on pod/server.
- Android app builds.
- Android app points to the pod backend.
- Register/login works.
- Android sends chat to backend.
- Backend calls OpenAI using backend env key.
- OpenAI answer returns to Android.
- Messages save locally in Android Room.
- App can be closed/reopened and messages are still visible.
- Later chat requests include recent local context from device storage.
- Clear/delete local data works.
- Anything unfinished is documented with exact files and exact reason.

## Required final report

Create or complete:

```text
FINAL_CONTRACTOR_HANDOFF_REPORT.md
```

The report must include what you fixed, exact files changed, what you tested, evidence paths/screenshots/logs, environment variables needed, how to add my OpenAI key, how to add my RunPod URL, how to start/stop backend on pod, how to collect logs, how to build Android, and remaining blockers.

## Acceptance criteria

Payment is released only after I receive:

1. Updated project zip.
2. Completed `FINAL_CONTRACTOR_HANDOFF_REPORT.md`.
3. Proof backend ran on pod/server.
4. Proof Android built and ran.
5. Proof Android connected to pod backend.
6. Proof OpenAI response came through backend.
7. Proof local messages survived app restart.
8. Clear list of anything still unfinished.

Do not add new features unless needed to make the existing core flow work.
Do not fake billing, ads, OpenAI, RunPod, or launch success.
