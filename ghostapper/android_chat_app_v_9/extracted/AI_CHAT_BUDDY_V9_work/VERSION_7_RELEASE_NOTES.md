# AI Chat Buddy Version 7 Release Notes

Version: 7.0.0
Date: 2026-05-02

## Purpose of V7

V7 is a handoff-hardening pass. The main goal was to reduce the amount of work left for the Fiverr/Upwork developer by making the Android local context memory path more real, fixing a visible Compose wiring bug, and documenting the exact handoff expectation.

## What changed

### Android local recent-context memory

Added a lightweight local memory table:

- `local_context_memory`
- Stores short rolling context notes per conversation on the user's device.
- Keeps up to 40 local memory notes per conversation.
- Does not require backend server chat storage.
- Is included in the recent context sent to the backend when the user sends a message.
- Respects the local `save_chat_history` privacy setting.
- Is deleted when the user clears a conversation, deletes a conversation, or deletes all local chat data.

This is intentionally not advertised as human-like permanent memory. It is a workable local recent-context system that gives the developer a real foundation to finish and polish.

### Android chat repository

The Android `ChatRepository` now:

- Reads privacy settings before sending.
- Builds recent local context internally.
- Sends recent local context to `/api/chat`.
- Stores user and assistant messages only when local history is enabled.
- Stores compact local memory snippets after successful assistant replies.
- Clears associated local memory together with message deletion.

### Android database

The Room database version was bumped to `4` because a new entity was added.

### Compose wiring fix

Fixed `LoginRegisterScreen` so it receives `AdRepository` and `BillingRepository` instead of referencing unavailable variables. This was a likely compile blocker in V6.

### Backend context allowance

The backend context sanitizer now accepts up to 24 recent context items instead of 12, so the Android app can send a mix of recent messages and local memory notes.

### Version bump

Android and backend version references were bumped to `7.0.0`.

## What is still manual or not fully complete

- OpenAI API key must be supplied by the tester/developer through backend environment variables.
- RunPod deployment must be tested in a real RunPod account.
- Google Play Billing must be wired to real Play Console products.
- Real AdMob IDs and personal ad links must be supplied by the owner.
- Legal documents are drafts and need final owner/legal review.
- Backend tests could not run in this container because `sqlalchemy` is not installed here.

## Required developer validation

The developer must verify:

- Backend dependency install.
- Backend startup.
- `/health`, `/api/status`, and `/api/self-check`.
- Register/login.
- Android build.
- Android login/register flow.
- Android chat send and receive.
- Android recent local context memory improves continuity across turns.
- Privacy toggles delete/disable local stored history as expected.
- RunPod deployment using developer's own RunPod account.
- OpenAI response using developer's own OpenAI API key.
