# Common Errors

> **STATUS: WORKING TROUBLESHOOTING NOTES FOR THE IMPLEMENTED LOCAL CORE**

## `CSRF_TOKEN_REJECTED`

The form token is absent, expired because the server restarted, or does not match the current server.

Reload the form from the running application and submit again. Automated clients must first fetch a page and use its hidden token. Do not disable this check to make a test easier.

## `ORIGIN_REJECTED` or Host rejection

A state-changing browser request did not come from the server's accepted origin/host context.

Use the exact URL printed by the server. Reverse proxies and remote deployment are not supported production configurations.

## Non-loopback binding is disabled

The browser server defaults to a trusted local boundary. `--allow-remote` is required for another bind address.

# DANGER

Remote mode has no authentication or permissions.

## Attachment validation error

Check configured size, extension, MIME, image type, and required-field policy. The browser also enforces independent 64 MiB file, 128 MiB request, 20-file, and 1 MiB text-field limits.

A failed multi-upload form is intended to leave the whole submitted operation unapplied. Report any partial commit as a correctness defect and add a regression test.

## Preview is unavailable

Preview can be disabled globally or for one field. Download and preview are separate permissions in the current local model.

## `BACKUP_DEFINITION_MISMATCH`

The backup's canonical application definition differs from the current configuration. Use the correct configuration.

`--allow-definition-mismatch` is for controlled migration development only. It does not perform a schema migration.

## Interrupted restore marker

Application initialization attempts recovery automatically. Preserve the database, attachment directory, and restore marker before manual intervention. Run attachment verification after recovery.

## `UNRESOLVED_RELATIONSHIP_IMPORT`

Append import will not silently reuse database-local numeric IDs. Include the related parent records, use stable unique relationship values, or explicitly opt in with `--allow-existing-relationship-ids` after reviewing the destination data.

## NOT FINISHED

This guide does not cover production hosting, authentication, cloud storage, malware response, advanced migrations, installers, or every operating-system failure.
