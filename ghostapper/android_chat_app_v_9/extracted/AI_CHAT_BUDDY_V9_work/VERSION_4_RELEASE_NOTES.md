# AI Chat Buddy — Version 4 Release Notes

Date: 2026-05-02

## V4 focus
V4 continues the scaffold from V3 and gives the Android side a real wiring pass instead of leaving the UI as disconnected screens.

## Added / improved
- Android app now has an `AppContainer` that wires Room, Retrofit, Moshi, OkHttp, AuthRepository, and ChatRepository.
- Android Gradle config now enables Compose with the Kotlin Compose plugin and exposes `BuildConfig.BACKEND_BASE_URL`.
- Login and register screens now call the real AuthRepository through ChatViewModel.
- Chat screen now binds to Room conversation/message flows.
- Send button now calls the backend `/api/chat` endpoint when logged in.
- Conversation creation, selection, clear, delete, and local privacy deletion are wired through ChatViewModel.
- Local failed sends are recorded visibly instead of silently disappearing.
- Backend version bumped to 4.0.0.
- API models and Retrofit interface expanded to cover conversation endpoints.

## Still honest / not faked
- Google Play Billing is still NOT_CONFIGURED until real Play Console product IDs exist.
- AdMob uses test/default placeholder metadata until real ad unit IDs are configured.
- Backend OpenAI chat remains NOT_CONFIGURED until `OPENAI_API_KEY` is set in the RunPod environment.
- Android cannot be fully Gradle-built in this container because the project does not include a Gradle wrapper and Android SDK validation is environment-dependent.
- Backend tests could not run in this container because Python dependency `sqlalchemy` is not installed here. Run `pip install -r backend/requirements.txt` first.
