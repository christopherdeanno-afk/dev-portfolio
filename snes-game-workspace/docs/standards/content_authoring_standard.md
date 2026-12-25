---
russian_doll:
  document_id: DOC-987B66477DDE
  temporal_state: current
  authority: local_owner
  effective_pass: 2
  source_path: docs/standards/content_authoring_standard.md
---
# Content Authoring Standard

Human- and AI-authored shipped content follow the same promotion pipeline.

Required:
- stable canonical content ID;
- schema-valid bounded fields;
- declared category/tags/compatibility;
- resolving content/asset/localization references;
- provenance/license metadata for imported third-party source;
- deterministic selection ordering/weights;
- balance/fairness/solvability metadata where relevant;
- no arbitrary executable code.

Promotion:
draft -> schema -> semantic/reference validation -> duplicate/similarity review -> domain balance/solvability tests -> generation simulation -> approved runtime bundle.

AI mass generation creates drafts; validation decides what ships.
