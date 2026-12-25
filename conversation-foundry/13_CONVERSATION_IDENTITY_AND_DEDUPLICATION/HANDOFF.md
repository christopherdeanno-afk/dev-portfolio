# Conversation Identity and Deduplication Handoff

Executable identity primitives: `51_PRODUCT_SOURCE/src/conversation_foundry/identity.py`.
Storage/application of identity: `storage.py` and `pipeline.py`.

The safest future behavior for changed content remains fail-closed until there is a version-history design backed by real-provider evidence. Do not silently update or merge canonical rows.
