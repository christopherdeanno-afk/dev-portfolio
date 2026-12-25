# AI Chat Buddy — V2 Release Notes

V2 continues the original direction: a complete Android + RunPod backend scaffold for a real AI chat buddy app where the phone never stores the OpenAI API key.

## V2 upgrades completed

- Backend version bumped to 2.0.0.
- Added server-side conversation persistence models.
- Added authenticated conversation list/create/rename/delete endpoints.
- Added authenticated message read and clear endpoints.
- Added user data export endpoint.
- Added privacy opt-out update endpoint.
- `/api/chat` now stores user and assistant messages server-side when the model call succeeds.
- `/api/chat` now creates a missing conversation automatically instead of failing if the client sends a new conversation id.
- Auth login now blocks deleted accounts.
- Delete-account now hides conversations.
- Response schema now returns `conversation_id` with chat responses.
- Startup truth report updated for V2.

## Important truth

This is still a scaffold, not a Play-Store-ready signed production release. Real launch still requires your actual RunPod URL, OpenAI API key, Play Billing products, AdMob app/ad unit IDs, privacy policy URL, terms URL, Google Play listing, and final Android signing setup.

The backend code is designed not to fake configured services. Missing OpenAI, billing, or ads configuration returns explicit NOT_CONFIGURED / NOT_IMPLEMENTED states instead of pretending to work.
