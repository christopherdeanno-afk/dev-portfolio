# CAPABILITY REGISTRY

| capability | status | implemented | configured | safe_to_use | evidence | notes | next_step |
|---|---|---:|---:|---:|---|---|---|
| auth | ACTIVE | yes | yes-dev | yes | backend app/auth.py | email verification NOT_IMPLEMENTED | set strong JWT_SECRET |
| chat | NOT_CONFIGURED | yes | no | blocked | /api/chat | requires OPENAI_API_KEY | configure env |
| streaming_chat | NOT_IMPLEMENTED | no | no | no | /api/chat/stream | explicit stub | implement SSE |
| billing | NOT_CONFIGURED | partial | no | no | Android BillingRepository | Play products missing | create Play Console IDs |
| subscription_entitlements | NOT_CONFIGURED | partial | no | no | backend billing.py | server verification NOT_IMPLEMENTED | configure Google API |
| tip_jar | NOT_CONFIGURED | partial | no | no | TipJarScreen | fixed $5/$10 product IDs | configure Play products |
| personal_ads | NOT_CONFIGURED | yes | no | yes-hidden | /api/ads/personal-banner | no ad if no config | add config |
| google_ads | NOT_CONFIGURED | partial | no | no | AdBanner.kt | requires AdMob IDs | configure AdMob |
| local_history | ACTIVE | yes | yes | yes | Room entities/DAO | device-local | build Android |
| privacy_controls | ACTIVE | yes | yes | yes | PrivacyControlsScreen | templates not legal advice | review |
| data_sharing_opt_out | ACTIVE | yes | yes | yes | AppSettings | optional logs minimized | test UX |
| cost_tracking | ACTIVE | yes | yes | yes | cost_tracking.py | UNKNOWN if unavailable | monitor logs |
| RunPod deployment | ACTIVE | yes | no | yes | scripts/ | requires pod | run bootstrap |
| GitHub push script | APPROVAL_REQUIRED | yes | no | blocked | script name | requires explicit env | approve manually |
| OpenAI backend | NOT_CONFIGURED | yes | no | blocked | openai_client.py | key backend-only | set OPENAI_API_KEY |
| Android build | NOT_CONFIGURED | scaffold | no | no | android/ | Gradle not run here | run on RunPod/Studio |
| Google Play compliance docs | READ_ONLY | yes | no | no | docs/ | templates only | legal review |
| server-side billing verification | NOT_IMPLEMENTED | stub | no | no | /api/billing/verify | no fake verification | implement Google API |
| AdMob integration | NOT_CONFIGURED | scaffold | no | no | build.gradle + UI | no IDs | configure IDs |

## V3 privacy correction

- local_history: ACTIVE — Room schema exists; UI binding scaffolded.
- backend_raw_chat_storage: DISABLED_FOR_SAFETY — disabled by default via ALLOW_SERVER_CHAT_STORAGE=false.
- android_screen_shell: ACTIVE scaffold — all required screen homes visible; full ViewModel binding remains NOT_IMPLEMENTED.


## V6 capability updates

- runtime_env_drop_zone: ACTIVE — `runpod_env/backend.env.example` exists; real `backend.env` is gitignored.
- pod_control_menu: ACTIVE — `scripts/pod_control.sh` exists for SSH management.
- personal_ads_android_fetch: ACTIVE / NOT_CONFIGURED — Android repository calls backend; owner must supply config.
- admob_banner_container: ACTIVE / NOT_CONFIGURED — `AdView` path exists; owner must supply IDs.
- billing_product_query: ACTIVE / NOT_CONFIGURED — ProductDetails query exists; Play Console products required.
- billing_purchase_launch: ACTIVE / NOT_CONFIGURED — launch path exists; requires ProductDetails from Google Play.
- tip_jar_purchase_buttons: ACTIVE / NOT_CONFIGURED — buttons call BillingRepository; products required.
- privacy_toggles: ACTIVE — local settings write path exists.
- server_side_billing_verification: NOT_IMPLEMENTED — endpoint exists but Google Play Developer API verification must be implemented/configured.
