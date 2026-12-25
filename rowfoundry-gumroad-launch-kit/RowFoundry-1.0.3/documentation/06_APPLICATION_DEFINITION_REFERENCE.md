# 06 — Application Definition Reference

> **STATUS: WORKING VERSION 1 WITH DIRECT RELATIONSHIPS AND LOCAL ATTACHMENT SETTINGS**

## Top-level shape

```json
{
  "schema_version": 1,
  "application": {
    "name": "My App",
    "package": "my_app",
    "description": "Local records.",
    "theme": "clean_light"
  },
  "entities": [],
  "features": {
    "search": true,
    "attachments": {
      "enabled": true,
      "general_record_attachments": true,
      "max_size_bytes": 10485760,
      "allowed_extensions": [".pdf", ".txt", ".png"],
      "allowed_mime_types": ["application/pdf", "text/plain", "image/png"],
      "image_preview": true
    },
    "backup_restore": true
  }
}
```

Identifiers begin with a lowercase letter and contain lowercase letters, numbers, and underscores.

## General field properties

- `name`: required identifier.
- `type`: required supported type.
- `label`: optional display label.
- `required`: optional boolean.
- `unique`: optional boolean.
- `searchable`: optional boolean.
- `default`: optional literal, `$now`, or `$today`.
- `options`: required non-empty string array for `choice` and `multi_choice`.

## Relationship properties

A `relationship` field requires:

```json
{
  "name": "owner_id",
  "type": "relationship",
  "required": false,
  "relationship": {
    "target_entity": "person",
    "target_field": "_id",
    "display_field": "name",
    "on_delete": "set_null"
  }
}
```

- `target_entity`: existing entity.
- `target_field`: defaults to `_id`; custom targets must be supported unique scalar fields.
- `display_field`: readable selector label.
- `on_delete`: `restrict`, `cascade`, or `set_null`.

`set_null` is invalid for a required relationship. Relationship defaults are unsupported.

## Attachment application settings

`features.attachments` may be `true`, `false`, or an object.

- `enabled`: enables attachment operations.
- `general_record_attachments`: permits files not tied to one configured field.
- `max_size_bytes`: default maximum per file.
- `allowed_extensions`: optional lowercase extension allowlist including the leading dot.
- `allowed_mime_types`: optional lowercase MIME allowlist.
- `image_preview`: enables supported raster-image previews.

## File/image field settings

```json
{
  "name": "document",
  "type": "file",
  "required": false,
  "attachment": {
    "max_size_bytes": 5242880,
    "allowed_extensions": [".pdf", ".txt"],
    "allowed_mime_types": ["application/pdf", "text/plain"],
    "preview": false
  }
}
```

Field settings override application defaults when supplied. `image` fields default to PNG, JPEG, GIF, and WebP signature validation and preview-compatible MIME types.

File/image fields cannot be unique, searchable, or assigned ordinary defaults. Their database values are managed attachment IDs, not paths.

## Feature-flag truth

A feature flag does not create an implementation by itself. Hooks, automation, authentication, FastAPI, and other unfinished systems remain unfinished even if arbitrary keys appear in `features`.
