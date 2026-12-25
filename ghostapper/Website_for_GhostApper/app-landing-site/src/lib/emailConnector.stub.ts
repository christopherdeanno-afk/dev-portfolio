/**
 * FUTURE FEATURE STUB: Email Connector
 *
 * Current MVP behavior:
 * - Does not send or receive custom domain email.
 * - Contact/support pages use the configured Gmail address.
 *
 * Future behavior:
 * - Connect to an SMTP/API provider.
 * - Send contact form submissions.
 * - Optionally support IMAP/API reading through an admin interface.
 *
 * Contractor instructions:
 * 1. Replace this stub with a real provider adapter.
 * 2. Add required environment variables to .env.example.
 * 3. Update docs/EMAIL_CONNECTOR_STUB.md.
 * 4. Add tests.
 */

export type EmailConnectorStatus = 'STUB_ONLY' | 'NOT_CONFIGURED' | 'CONFIGURED';

export async function sendEmailStub() {
  return {
    ok: false,
    status: 'STUB_ONLY' as EmailConnectorStatus,
    message: 'Email connector is intentionally not implemented in MVP.'
  };
}
