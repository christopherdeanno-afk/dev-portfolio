# Pass 01 Bounded Vertical Slice Requirements

Status: ACCEPTED FOR DEVELOPMENT AND VERIFIED AGAINST CONTROLLED FIXTURES
Date: 2026-08-09

## Scope

The pass must prove one complete local data path using a controlled synthetic
ChatGPT-style `conversations.json` fixture profile.

Required behavior:

1. Accept one regular JSON file through an explicitly selected synthetic
   ChatGPT-style import route.
2. Reject symlink sources in this slice.
3. Preserve a separate source copy before parsing.
4. Verify source/preserved-copy equality with SHA-256 and byte size.
5. Record only route hints in the custody manifest until parser acceptance
   establishes the bounded provider/format profile.
6. Parse conversation identity, title, timestamps, current node, text messages,
   roles, message/node identity, parent-node relationship, and raw source records.
7. Fail closed on non-text message content rather than silently dropping it.
8. Normalize parsed records into canonical in-memory records.
9. Persist import, conversation, and message records in a local SQLite database
   transaction with foreign-key constraints.
10. Retrieve the persisted conversation and messages in deterministic sequence.
11. Retain raw provider records alongside normalized values for provenance.
12. Provide a developer CLI capable of exercising import and retrieval.
13. Demonstrate the current product source contains no known AI-runtime imports
    and no network-library imports by static AST inspection. These scans are
    bounded evidence only and are not a product-wide guarantee.

## Explicitly outside pass scope

- compatibility with a real current ChatGPT export;
- automatic provider/format detection;
- attachments or non-text message content;
- duplicate/repeated import handling;
- full-text indexing or search;
- desktop GUI;
- encryption, broad privacy/security guarantees, or hardened sandboxing;
- customer packaging or release readiness;
- product-wide offline or no-AI-runtime guarantees.
