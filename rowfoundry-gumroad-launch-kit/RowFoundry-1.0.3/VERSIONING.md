# Versioning Policy

The project uses semantic versioning: `MAJOR.MINOR.PATCH`.

- `PATCH`: backward-compatible bug fixes and documentation corrections
- `MINOR`: new backward-compatible features or supported configuration properties
- `MAJOR`: incompatible configuration, storage, CLI, generated-project, or backup-format changes

Pre-1.0 releases may still change interfaces, but every incompatible change must be stated in `CHANGELOG.md` and accompanied by migration instructions. Backup and export format markers must not be reused for incompatible formats.
