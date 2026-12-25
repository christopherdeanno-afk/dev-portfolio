# SPEC-AI-CHAT-BUDDY

## Background
AI Chat Buddy is a friendly Android chat companion. The device stores chat history locally. The backend runs on RunPod and owns OpenAI credentials, operational state, billing verification stubs, logs, and self-checks.

## Requirements
### Must
- Android app with login/register, subscription/paywall, chat, sidebar conversations, local Room history, privacy controls, ads containers, tip jar, settings.
- Backend-only OpenAI key usage.
- FastAPI backend with auth, chat, self-check, capability registry, ads, billing status/verify stubs.
- Visible `ops_state/` and `logs/`.
- Loud structured failures.

### Should
- RunPod-first scripts for build, backend start, self-check, log collection, backup, state export.
- Google Play billing real client structure, marked `NOT_CONFIGURED` until Play Console products exist.
- Google Mobile Ads UI structure, marked `NOT_CONFIGURED` until IDs exist.

### Could
- Streaming chat endpoint exists as `NOT_IMPLEMENTED`.
- Custom tip amount UI stub is `NOT_IMPLEMENTED`.

### Won't
- Store user chat content permanently on backend by default.
- Automatically push to GitHub.
- Claim legal compliance completion.

## Method
```plantuml
@startuml
actor User
rectangle Android {
  [Compose UI] --> [ViewModels]
  [ViewModels] --> [Room Local Chat DB]
  [ViewModels] --> [Secure Auth Storage]
  [ViewModels] --> [Backend API Client]
  [BillingRepository] --> [Google Play Billing]
  [AdRepository] --> [AdMob SDK / Personal Ad API]
}
rectangle RunPod {
  [FastAPI] --> [SQLite]
  [FastAPI] --> [OpenAI Responses API]
  [FastAPI] --> [ops_state + logs]
}
[Backend API Client] --> [FastAPI]
@enduml
```

## Implementation
- Backend: FastAPI, SQLAlchemy, passlib bcrypt, JWT, structured result schemas, redacted error logging.
- Android: Kotlin, Compose, Material 3, Room, Retrofit/OkHttp, DataStore, Billing Library 8.3.0, Google Mobile Ads container.
- Deployment: Dockerfile.backend and RunPod shell scripts.

## Milestones
1. Configure RunPod env and run backend self-check.
2. Configure OpenAI key and verify `/api/chat`.
3. Open Android project in Android Studio and set backend URL.
4. Configure Play Console products and AdMob IDs.
5. Run full compliance review and Play Console Data Safety form.

## Gathering Results
Check `/api/self-check`, `ops_state/SELF_CHECK_REPORT.md`, backend tests, Android build logs, and manual Play Console configuration.

## Need Professional Help in Developing Your Architecture?
Please contact me at [sammuti.com](https://sammuti.com) :)
