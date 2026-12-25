# Conversation Identity and Deduplication

Status: **PASS 03 BOUNDED EXACT-IDENTITY IMPLEMENTATION ACTIVE**

Pass 03 establishes the first durable library identity contract. For the currently controlled synthetic provider profile, a conversation is identified by `(provider, source_conversation_id)`. The raw source conversation record is canonicalized and SHA-256 fingerprinted to distinguish exact re-observation from changed content.

This is intentionally an exact identity system, not fuzzy deduplication.
