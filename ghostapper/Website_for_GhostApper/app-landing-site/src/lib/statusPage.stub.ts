/**
 * FUTURE FEATURE STUB: Status Page Data Source
 *
 * Current MVP behavior:
 * - /status renders a reserved information page.
 * - No automated uptime monitor, hosted status service, or backend health polling is active.
 *
 * Future intended behavior:
 * - Read a local JSON status file or call the app backend health endpoint.
 * - Show website, backend, and app API status only after real checks exist.
 *
 * Required future env vars:
 * - STATUS_SOURCE_PATH optional local JSON status path.
 * - APP_BACKEND_HEALTH_URL optional backend health endpoint.
 *
 * Contractor instructions:
 * - Do not claim uptime data unless it is actually checked.
 * - Add tests for healthy, degraded, offline, and missing-data states.
 */

export function getStatusPageStub() {
  return {
    ok: false,
    status: 'STUB_ONLY',
    message: 'Status page automation is not implemented. This route is reserved for future uptime reporting.'
  };
}
