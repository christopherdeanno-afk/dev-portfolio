# Library Storage Handoff

Executable ownership remains in `51_PRODUCT_SOURCE/src/conversation_foundry/storage.py` plus the identity/model helpers it calls.

Critical invariant: canonical conversation rows represent stable library identity; import observations represent source sightings. Do not regress to attaching user organization to import receipts.

Changed records under a known identity currently fail closed. A future version-history design must be explicit rather than silently modifying this invariant.
