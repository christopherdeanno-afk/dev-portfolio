# VERSION 5 RELEASE NOTES — AI Chat Buddy

## What changed in V5

- Backend version moved to `5.0.0`.
- FastAPI startup was moved from deprecated `on_event` startup to a lifespan handler.
- Added global structured exception handlers so HTTP and unhandled backend errors return loud, diagnosable result payloads.
- Added `backend/app/time_utils.py` and moved backend-owned timestamps toward timezone-aware UTC helpers.
- Added `backend/app/privacy.py` with context sanitization and secret/message redaction helpers.
- OpenAI request context now runs through `sanitize_context()` before model calls.
- Error logs now use shared redaction logic before writing to `ops_state/ERROR_LOG.md` and `logs/errors/`.
- Cost logs use timezone-aware timestamps and continue to write `UNKNOWN` rather than fake prices when usage/cost data is unavailable.
- Added Android `LocalDataExport.kt` for local chat export scaffold.
- Added Android `PrivacyRepository.kt` for local privacy setting writes.
- Added Room DAO support for current conversation reads and privacy setting persistence.
- Android client app version moved to `5.0.0`.
- Backend test suite expanded from 9 to 12 tests.

## Still honest / not claimed

- Android Gradle build was not run in this environment.
- OpenAI live call was not run because no `OPENAI_API_KEY` is configured.
- Google Play Billing and AdMob remain `NOT_CONFIGURED` until Play Console / AdMob setup exists.
- Server-side Google Play purchase verification remains `NOT_IMPLEMENTED`.
- Final Google Play compliance remains manual and not legal advice.
