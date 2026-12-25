# Attachments

> **STATUS: WORKING HARDENED DATABASE-BACKED LOCAL ATTACHMENT SYSTEM**

`AttachmentManager` stores authoritative metadata in SQLite and binary objects under generated names. It supports field-linked and general record attachments, policy checks, SHA-256 verification, prepared staging, transaction-aware metadata writes, promotion, compensation, replacement, deletion, cleanup queues, and health diagnostics.

Application services stage every browser upload before live mutation and coordinate scalar values plus multiple attachment changes as one operation.

`AttachmentStore` remains only as a filesystem-only compatibility API for older callers. New code must use `AttachmentManager`. Automatic migration from legacy folders is not implemented.

Cloud storage, malware scanning, deep non-image content inspection, thumbnails, conversion, and OCR are not implemented.
