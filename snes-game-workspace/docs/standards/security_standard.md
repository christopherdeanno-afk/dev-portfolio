---
russian_doll:
  document_id: DOC-FF4EBBD53F38
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/security_standard.md
---
# Security Standard

- local save data is untrusted for external economic value;
- network/service input is untrusted and bounded before allocation;
- secrets/tokens never enter logs or committed config;
- release dependencies are pinned/audited/licensed;
- authoritative item issuance/ownership/limited supply stays server-side when activated;
- transaction mutations use replay/idempotency protections where appropriate;
- downloaded content cannot contain arbitrary executable code;
- content/hotfix bundles may require signature/hash verification per release policy.
