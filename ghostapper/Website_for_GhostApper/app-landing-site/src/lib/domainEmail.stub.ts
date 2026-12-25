/**
 * FUTURE FEATURE STUB: Domain Email
 *
 * Current MVP behavior:
 * - The public website uses the owner Gmail address from src/content/site.yaml.
 * - No custom domain mailbox, SMTP sender, IMAP reader, or webmail bridge is active.
 *
 * Future intended behavior:
 * - Point Porkbun DNS/MX records to the selected provider.
 * - Optionally send form notifications through SMTP/API provider.
 *
 * Required future env vars:
 * - SUPPORT_EMAIL after domain email exists.
 * - SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD only after SMTP is chosen.
 *
 * Contractor instructions:
 * - Do not build a production email server in this project.
 * - Keep credentials out of source zips.
 * - Update docs/PORKBUN_DNS.md and docs/EMAIL_CONNECTOR_STUB.md when configured.
 */

export const domainEmailStatus = 'NOT_CONFIGURED';
