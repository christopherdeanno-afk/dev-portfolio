# Conversation Identity and Deduplication Requirements

- Derive stable internal identity deterministically from provider + source conversation ID.
- Retain a deterministic raw-record fingerprint for accepted canonical observations.
- Reuse the canonical conversation only when stable identity and fingerprint agree.
- Record every accepted import observation even when canonical identity is reused.
- Reject differing content under an existing stable identity until version/merge semantics are explicitly designed.
- Reject duplicate stable identity within one source import.
- Permit legacy consolidation only when duplicate raw records are exact.
- Never claim real-provider ID stability without real-export evidence.
- Keep fuzzy/content similarity matching outside this bounded contract.
