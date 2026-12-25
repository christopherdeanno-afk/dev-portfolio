# AI Chat Buddy — V3 Release Notes

V3 is a continuation patch over V2 focused on privacy correctness, truthful status reporting, and a more complete Android screen shell.

## V3 upgrades completed

- Backend version bumped to 3.0.0.
- Added `ALLOW_SERVER_CHAT_STORAGE=false` default.
- Changed `/api/chat` so raw user/assistant messages are not persisted by default.
- Changed conversation message reads to return empty local-first results unless server storage is explicitly enabled.
- Changed data export to avoid raw chat content by default.
- Added regression test for no server-side chat message persistence by default.
- Expanded Android Compose screen shell with visible homes for Login/Register, Subscription, Main Chat, Settings, Privacy Controls, Tip Jar, Manage Subscription, Terms/User Agreement, About, and Debug Status.
- Fixed Android UI status text so dev-only navigation is labeled READ_ONLY and does not fake login or backend success.

## Current truth

The backend is testable and structured. Android is still a scaffold-level project that should be opened in Android Studio or built on a RunPod pod with Android SDK installed. No Google Play, OpenAI, AdMob, or billing success is faked.

## Privacy correction

Backend conversation/message tables still exist for future optional server-side state, but raw chat message persistence is disabled unless explicitly enabled by environment variable. The intended product behavior remains: chat history lives locally on Android via Room.
