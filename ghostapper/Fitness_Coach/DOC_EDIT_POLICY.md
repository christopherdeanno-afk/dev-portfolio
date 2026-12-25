# Documentation Edit Policy

Last updated: April 29, 2026

Purpose: protect capability, context depth, and trust.

## Rules

1. No lossy replacement of long-form docs without explicit approval.
2. Prefer additive updates:
   - keep concise docs
   - add deep docs (`*_DETAILED.md`) for full context
3. If reducing or rewriting a doc, preserve original content in:
   - side-by-side file, or
   - timestamped backup in project root
4. Always log major doc transformations in this file with:
   - what changed
   - why
   - whether content was removed
5. Reindex after doc changes that should affect model reasoning.

## Current Baseline

Primary concise docs:
- README.md
- QUICKSTART.md
- LAYMAN_GUIDE.md
- USER_MANUAL.md
- TECHNICAL_README.md
- TESTING_GUIDE.md

Primary deep docs:
- USER_MANUAL_DETAILED.md
- TECHNICAL_README_DETAILED.md
- TESTING_GUIDE_DETAILED.md

## Change Log

### 2026-04-29
- Added deep-reference docs to restore high-detail guidance after earlier compact rewrites.
- Established no-loss policy for future doc edits.
