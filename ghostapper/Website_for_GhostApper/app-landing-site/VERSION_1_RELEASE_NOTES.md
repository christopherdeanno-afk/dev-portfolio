# Version Notes

## v0.4.0 production-seed build pass

- Fixed Astro check failure by adding Node type definitions to dev dependencies.
- Completed `package-lock.json` through real dependency installation.
- Preserved all required docs, routes, scripts, config, stubs, and source-zip workflow files.
- Expanded configurable content in `src/content/site.yaml`.
- Expanded legal/support content in `src/content/legal.yaml`.
- Added reusable components:
  - `LegalPage.astro`
  - `LaunchReadiness.astro`
  - `SupportInstructions.astro`
  - `StubStatusPanel.astro`
- Improved header metadata, canonical URLs, manifest link, and social meta tags.
- Improved homepage into a fuller production-seed landing page.
- Verified `npm run check`, `npm run build`, and `npm run scaffold-check`.

## Still intentionally stub-only

- Email connector
- Contact form storage
- Ads provider
- Blog/news publishing
- Status automation
- Account/dashboard/admin/auth
