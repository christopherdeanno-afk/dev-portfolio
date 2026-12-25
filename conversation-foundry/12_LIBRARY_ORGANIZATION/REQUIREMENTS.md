# Library Organization Requirements

- Store organization locally in the same development library database.
- Attach organization to canonical conversation identity.
- Normalize user-visible names deterministically using the current bounded normalization rules.
- Enforce case-insensitive normalized tag uniqueness.
- Enforce normalized sibling-folder uniqueness.
- Reject invalid/control-character names.
- Prevent folder-parent cycles.
- Prevent deletion of occupied folders or folders with children.
- Maintain at most one active folder assignment per canonical conversation under the current contract.
- Make favorite and assignment operations idempotent where appropriate.
- Keep organization independent of AI inference and real-provider compatibility.
