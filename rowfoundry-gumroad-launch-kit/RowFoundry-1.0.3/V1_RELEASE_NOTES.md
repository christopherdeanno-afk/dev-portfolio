# RowFoundry 1.0.3 Release Notes

> **DONE:** RowFoundry is a Linux-verified, Gumroad-ready single-developer commercial source release with a buyer policy pack.
>
> **NOT FINISHED:** Windows/macOS buyer-flow validation and all public-hosting claims remain out of scope.
>
> **NEXT:** relationship query usability in a later minor release.

## What changed for V1.0.3

- Added a single-developer commercial EULA for unlimited End Products and clear restrictions on redistributing RowFoundry itself.
- Added a 14-day Gumroad refund policy, buyer privacy notice, and best-effort receipt-reply support/update policy.
- Added ready-to-paste Gumroad product listing copy at `GUMROAD_LISTING.md`.
- Added a tested, no-assumptions [Buyer Quick Start](BUYER_QUICKSTART.md) and
  a click-by-click [Gumroad Publish Guide](GUMROAD_PUBLISH_GUIDE.md).
- Added a product cover, two honest local-browser screenshots, and a product
  boundary diagram under `marketing/`.
- Clarified that Linux with Python 3.11 is verified; Windows and macOS are not yet claimed as supported buyer flows.
- Bumped the package, runtime, generator, browser server, manifests, and documentation to 1.0.3.

## V1 foundation retained

- Forked from the immutable Git tag `legacy-v0.3.1-pass04a`.
- Fixed the Python 3.11 f-string incompatibility in the browser list view.
- Renamed the distribution, import package, commands, generated runtime, server identity, archive root, and release artifact to RowFoundry.
- Added a reproducible Python 3.11 development environment and made Ruff and strict mypy required CI gates.
- Fixed strict static typing findings and ensured local cache directories do not create false runtime-database test failures.

## Local validation recorded for this release

- Python 3.11 source compilation passed.
- 109 automated tests passed.
- Ruff check and formatter check passed.
- Strict mypy passed.
- Truth audit, working-core verification, wheel installation, package creation, and fresh archive verification passed.

## Compatibility note

This is a new product identity. The Python import changes from `python_application_starter_kit` to `rowfoundry`, and commands change from `python-app-kit` to `rowfoundry`. Existing generated projects remain self-contained snapshots; regenerate or migrate them deliberately rather than mixing runtimes.
