# Attachments and File Storage

> **STATUS: WORKING AND HARDENED LOCAL STORAGE — NOT CLOUD STORAGE OR MALWARE-SAFE CONTENT MANAGEMENT**

## DONE

Version 1.0.3 supports:

- database-backed attachment metadata;
- generated object filenames outside user-controlled paths;
- general record attachments;
- configured `file` and `image` fields;
- browser and CLI add, list, download, preview, replace, delete, and verify;
- size, extension, declared/derived MIME, supported-image signature, and SHA-256 checks;
- missing, tampered, orphaned, broken-link, field-mismatch, and cleanup-queue diagnostics;
- staged all-or-nothing browser create/update operations;
- compensation for promoted files after database or later promotion failure;
- durable cleanup work for deletion paths;
- streamed browser upload parsing into temporary files;
- chunked browser downloads;
- preview-policy enforcement at HTML and endpoint boundaries;
- backup/restore integration.

`file` and `image` database values are attachment IDs. Direct writes through ordinary CRUD are rejected.

## Browser limits

The built-in development server enforces:

- 64 MiB maximum per browser-uploaded file;
- 128 MiB maximum multipart request;
- 20 uploaded files per request;
- 1 MiB maximum text field.

Application and field policy can impose smaller limits. CLI attachment behavior follows the configured application/field policy and is not a promise of unlimited safe storage.

## Transaction truth

SQLite and the filesystem cannot share one native transaction.

The runtime therefore:

1. writes uploads into private staging files;
2. validates every file before live mutation;
3. performs scalar and attachment-metadata changes inside a database transaction;
4. promotes staged objects;
5. removes promoted objects if a later action fails;
6. records durable cleanup work when deletion cannot complete immediately.

The V1 hardening failure tests prove the implemented compensation paths. They cannot prove immunity to every power-loss, hardware, antivirus, network-filesystem, or operating-system failure.

## MIME and content truth

Supported image types receive signature checks. Other files are checked against the browser declaration or filename-derived MIME type and configured policy.

This is **not** deep format validation, malware scanning, sandboxing, or content moderation.

## Preview policy

Global `features.attachments.image_preview` controls the default. A field attachment `preview` setting can override the global value. A disabled preview is omitted from rendered HTML and rejected at the direct preview endpoint.

Download remains separate from preview policy.

## NOT FINISHED

- Cloud object storage
- Malware scanning
- Full format/content detection
- Thumbnails, resizing, conversion, OCR, or media processing
- Storage quotas per user or tenant
- Deduplication and retention policies
- Encrypted object storage or key management
- Legacy attachment migration
