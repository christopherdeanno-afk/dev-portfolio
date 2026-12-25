---
russian_doll:
  document_id: DOC-B7912963E4B4
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/localization_standard.md
---
# Localization Standard

User-facing text uses stable string/message IDs, never source-code English as identity.

- UTF-8;
- locale-aware formatting at presentation boundary;
- plural/number/date formatting through localization layer;
- declared font fallback coverage;
- generated NPC/item/story text composes from structured localized templates/tokens rather than blindly concatenating English fragments;
- UI tolerates expansion/variable glyph metrics;
- pseudo-localization is part of QA.
