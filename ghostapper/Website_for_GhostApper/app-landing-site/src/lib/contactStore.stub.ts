/**
 * FUTURE FEATURE STUB: Contact Message Store
 *
 * Current MVP behavior:
 * - Contact page links to the configured Gmail address.
 * - No form submissions are stored by default.
 *
 * Future behavior:
 * - Store contact form submissions in SQLite or JSON.
 * - Add admin review flow if dashboard is enabled.
 *
 * Contractor instructions:
 * 1. Decide whether storage should be SQLite, JSON, or external.
 * 2. Add persistence location to .env.example.
 * 3. Update docs/CONTACT_FORM_STUB.md.
 * 4. Add tests for message validation and storage.
 */

export async function saveContactMessageStub() {
  return {
    ok: false,
    status: 'STUB_ONLY',
    message: 'Contact storage is intentionally not implemented in MVP.'
  };
}
