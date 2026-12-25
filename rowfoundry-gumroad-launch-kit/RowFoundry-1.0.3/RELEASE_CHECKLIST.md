# Release Checklist — RowFoundry 1.0.3

> **DONE:** technical gates and a single-developer Gumroad buyer policy pack are complete.
>
> **NOT FINISHED:** Windows/macOS buyer-flow validation and public-hosting clearance.
>
> **NEXT:** keep this checklist current for every release artifact.

## Technical release gates

- [x] Version, import package, CLI commands, generated runtime, server identity, ZIP root, and manifests use RowFoundry 1.0.3.
- [x] Python 3.11 compilation passes.
- [x] Full suite passes: 109 tests.
- [x] Ruff check and formatter check pass.
- [x] Strict mypy passes.
- [x] Truth audit and working-core verification pass.
- [x] Wheel builds and installs into a clean virtual environment.
- [x] Release ZIP has an exact manifest, SHA-256 checksum, safe paths, and no duplicate members.
- [x] Exact extracted ZIP reruns the core validation and isolated-install verification.
- [x] CI requires Ruff and strict mypy rather than treating them as advisory.

## Product boundary

- [x] Loopback browser default, CSRF, Origin, Host, and security headers are documented accurately.
- [x] Authentication, permissions, remote hosting, cloud storage, and malware scanning are explicitly excluded.
- [x] Relationship-query, migration, platform, and attachment limitations are stated in current documentation.
- [ ] GitHub Actions has been observed passing on its configured Python matrix.
- [ ] Windows, macOS, and Linux buyer flows have been exercised.

## Commercial buyer-release gates

- [x] Single-developer EULA with commercial End Product and source-redistribution terms.
- [x] 14-day Gumroad refund policy, buyer privacy notice, and best-effort receipt-reply support boundary.
- [x] Buyer-facing source-product description, requirement, limitation, and refund copy.
- [x] Storefront positioning as a local Python/SQLite CRUD source generator, not a hosted SaaS starter.
- [ ] Windows and macOS buyer flows have been exercised.

Represent 1.0.3 as a Linux-verified local source product. Do not claim broad
platform support, hosted-service safety, authentication, or enterprise use.
