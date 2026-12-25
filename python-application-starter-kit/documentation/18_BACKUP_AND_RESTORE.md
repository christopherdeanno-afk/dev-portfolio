# Backup and Restore

> **STATUS: BACKUP FORMAT V3 WORKS FOR THE LOCAL APPLICATION CORE — TEST RESTORES BEFORE TRUSTING IMPORTANT DATA**

## DONE

Backup format v3 contains:

- SQLite database;
- managed attachment objects;
- application package identity;
- canonical application-definition SHA-256;
- schema/format metadata;
- per-file size and SHA-256 information;
- archive manifest information used during restore verification.

Restore:

1. reads and validates the backup manifest;
2. rejects an application-definition mismatch by default;
3. extracts into isolated staging;
4. validates the staged database and expected schema;
5. verifies staged attachment files;
6. records a durable restore phase marker;
7. swaps database and attachment resources with rollback paths;
8. validates the resulting live state;
9. removes recovery resources only after verification;
10. recovers an interrupted marker during application initialization.

## Definition mismatch

Normal restore requires the same application definition.

```bash
python -m python_application_starter_kit restore --config path/to/app_config.json --input backup.zip --yes
```

A controlled migration operator may use:

```bash
--allow-definition-mismatch
```

# DANGER

The override does not transform schemas. Database compatibility checks still run, and the option must not be part of normal beginner restore instructions.

## Failure truth

Pass 04A injects failures during staging and multiple swap phases. Tested failures recover or preserve the prior database and attachment tree.

SQLite and the filesystem still lack a shared native transaction. Recovery relies on ordinary filesystem replacement behavior, durable markers, and startup repair. Test backups and restores on the actual target platform and storage medium.

## NOT FINISHED

- Encrypted backups
- Cloud backup destinations
- Incremental/differential backups
- Scheduled backups
- Retention management
- Cross-definition migrations
- Guaranteed recovery across every hardware/filesystem failure
- User-facing restore wizard
