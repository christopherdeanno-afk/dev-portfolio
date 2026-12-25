# Tests Requirements

- Every executable product capability must have bounded unit/integration/end-to-end coverage appropriate to its claim.
- Closure runs compile product source first.
- Closure promotes `ResourceWarning` to an error.
- Provider-specific claims require real/sanitized provider evidence; synthetic fixtures alone cannot establish provider compatibility.
- Migration tests must exercise preserved legacy layouts rather than only fresh-schema behavior.
- Identity/dedup tests must prove rollback/conflict behavior, not just happy paths.
- Russian Doll navigation integrity is separate from product behavior evidence.
