# Google Play Compliance Backend Stubs — PLACEHOLDER_ONLY

These files reserve the exact backend surfaces needed before Google Play submission. They are deliberately
not a fake production backend. They are loud placeholders that let a future developer drop in a real domain,
real auth, real database, and real Google Play Billing Pub/Sub integration without redesigning the app.

## Required public URLs

Replace `https://example.com/...` everywhere before release:

- Privacy Policy: public 200 OK URL.
- Terms/EULA: public 200 OK URL, especially required if any UGC/social feature is enabled.
- Support URL: public 200 OK URL with a reachable support email/contact method.
- Web account deletion URL: public 200 OK page where users can request deletion without reinstalling the app.

## Reserved API routes

- `POST /api/account/delete`
- `POST /api/report-content`
- `POST /api/block-user`
- `POST /webhooks/google-play-billing`

## Production blockers

This directory is PLACEHOLDER_ONLY until all of these are true:

1. Real authentication/session validation exists.
2. Deletion requests delete or queue deletion of the authenticated user's account and associated data.
3. UGC report/block actions are persisted and enforced by content queries.
4. Google Play Billing RTDN messages are verified and applied to entitlement records.
5. The reviewer account is seeded in production with realistic data.
6. Public policy/support/deletion URLs return HTTP 200 and are linked from each app's Settings screen.
