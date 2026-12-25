# Requirements - Foundry Vault and Storage

- Human-readable Vault must be understandable without making it authoritative application identity.
- Unknown/unsupported file content must be preservable when safe ingestion succeeds.
- SHA-256 identity must be independent from filename/location.
- Multiple locations per asset are allowed.
- Managed copies require hash verification before promotion.
- External references must not be silently copied.
- Extraction must be bounded and capability-specific.
- Remote providers stay unimplemented hooks until verified.
- Recovery must preserve Vault bytes and verify managed asset integrity.
- Canonical ownership portability of assets remains a separate required future capability.
