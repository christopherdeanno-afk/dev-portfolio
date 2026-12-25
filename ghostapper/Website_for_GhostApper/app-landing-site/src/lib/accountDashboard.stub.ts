/**
 * FUTURE FEATURE STUB: Account and Dashboard
 *
 * Current MVP behavior:
 * - /account and /dashboard render safe reserved pages.
 * - No authentication, user database, sessions, billing access, or account recovery exists here.
 *
 * Future intended behavior:
 * - Connect to the real app backend after user accounts exist.
 * - Show account or subscription data only after privacy/terms copy is updated.
 *
 * Required future env vars:
 * - AUTH_SECRET future only.
 * - SESSION_STORAGE_PATH future only if local session storage is used.
 *
 * Contractor instructions:
 * - Do not add fake login forms that imply account support works.
 * - Add access-control tests before enabling navigation.
 */

export function getAccountDashboardStub() {
  return {
    ok: false,
    status: 'NOT_IMPLEMENTED',
    message: 'Account/dashboard behavior is intentionally not implemented in this website seed.'
  };
}
