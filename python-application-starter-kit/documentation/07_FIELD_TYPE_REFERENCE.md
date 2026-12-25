# 07 — Field Type Reference

> **STATUS: STORAGE AND VALIDATION WORKING; ADVANCED SEMANTICS PARTIAL**

- `text`, `long_text`, `phone`: text storage.
- `email`: basic address-shape validation.
- `url`: requires `http` or `https`.
- `integer`: integer conversion.
- `decimal`, `currency`: validated decimal stored as text.
- `boolean`: accepts boolean-like values.
- `date`: ISO `YYYY-MM-DD`.
- `datetime`: ISO datetime; naive input is treated as UTC.
- `choice`: one configured option.
- `multi_choice`: list restricted to configured options.
- `tags`: list of strings.
- `relationship`: referenced key type with a real SQLite foreign key on fresh databases.
- `file`, `image`: nullable integer attachment ID managed only by the attachment service.
- `computed_field`: read-only declaration; evaluation is not implemented.

## Relationship details

Relationships normally target `_id`. A custom target must be a supported unique scalar field. The browser renders a selector using `display_field`. Many-to-many helpers and general join queries are not implemented.

## File and image details

`file` and `image` values are not ordinary text and cannot be assigned a local path through create/update payloads. Upload through the browser or attachment CLI/service.

- `file` supports configured size, extension, and MIME policies.
- `image` additionally requires a recognized PNG, JPEG, GIF, or WebP signature.
- required file/image fields require an upload during attachment-aware creation.
- deleting a required field attachment is rejected; replace it or delete the record.
- the record stores the stable attachment ID.
- metadata stores original name, generated stored name, MIME, size, SHA-256, and timestamps.

This is local file handling, not malware scanning or cloud storage.
