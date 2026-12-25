# Email Connector Stub

## Current status

STUB_ONLY

## Current MVP behavior

The website displays a Gmail address and uses `mailto:` links.

## What this is not

This is not email hosting. This does not receive arbitrary email sent to `you@domain.com`.

## Future implementation options

- SMTP send-only connector.
- Email provider API connector.
- IMAP read/reply connector for an admin interface.
- Domain mailbox integration after provider/server exists.

## Files

- `src/lib/emailConnector.stub.ts`
- `.env.example`
- `src/pages/email-settings.astro`

## Contractor steps

1. Choose provider.
2. Add env vars.
3. Replace stub adapter.
4. Add tests.
5. Update this doc.
