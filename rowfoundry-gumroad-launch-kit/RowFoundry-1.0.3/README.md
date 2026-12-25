# RowFoundry

> **Version 1.0.3 — Linux-verified, Gumroad-ready commercial source release**
>
> RowFoundry builds configuration-driven, local Python and SQLite CRUD applications. It is deliberately source-first and loopback-first. It is not a hosted service, a no-code platform, or a public-network server.

## What works

- Versioned JSON application definitions, SQLite CRUD, additive migrations, search, filters, sort, limits, and offsets.
- Direct foreign-key relationships with `RESTRICT`, `CASCADE`, and `SET NULL` policies.
- Transactional relationship-aware import and safe append-import defaults.
- A local browser UI and CLI for records and managed attachments.
- Staged multi-upload browser edits, streamed upload/download paths, and preview policy enforcement.
- Verified backups, staged restore, rollback paths, and interrupted-restore recovery.
- Standalone generated projects, wheel installation checks, and release ZIP verification.

## Start locally

RowFoundry requires Python 3.11 or newer.

```bash
python -m pip install -e ".[dev]"
rowfoundry doctor
rowfoundry init-db --config examples/personal_records_manager/app_config.json
rowfoundry serve --config examples/personal_records_manager/app_config.json
```

The browser opens on `127.0.0.1` by default. Do not use `--allow-remote` on an untrusted network: RowFoundry has no accounts, authentication, or authorization.

## Release evidence

The V1 source tree was validated locally on Python 3.11 with:

```bash
python -m compileall -q src scripts tests
python -m pytest -vv -p no:cacheprovider
python -m ruff check .
python -m ruff format --check .
python -m mypy
python scripts/audit_project_truth.py
python scripts/verify_installation.py
python scripts/verify_isolated_install.py
python scripts/package_release.py
```

Read [V1 release notes](V1_RELEASE_NOTES.md), [the product boundary](PRODUCT_BOUNDARY.md), and [the current state](CURRENT_STATE.md) before describing or distributing the product.

New buyers should begin with [Buyer Quick Start](BUYER_QUICKSTART.md). The
seller-facing [Gumroad Publish Guide](GUMROAD_PUBLISH_GUIDE.md) explains how to
upload the release, terms, and marketing assets without making unsupported
claims.

## Important boundary

RowFoundry V1 is prepared as a single-developer commercial source product for
Gumroad. Read the [buyer terms](licenses/README.md) and
[Gumroad listing copy](GUMROAD_LISTING.md) before purchase or distribution.
It is verified on Linux with Python 3.11, not Windows or macOS, and it remains
unsuitable for public hosting or authenticated multi-user use.
