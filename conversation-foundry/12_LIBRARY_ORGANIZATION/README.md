# Library Organization

Status: **PASS 03 BOUNDED LOCAL ORGANIZATION IMPLEMENTED**

Pass 03 activates the first local organization layer in `51_PRODUCT_SOURCE/src/conversation_foundry/organization.py`.

The key design invariant is that organization belongs to the durable canonical conversation identity, not to an import receipt. Therefore an exact repeated import reuses the same conversation row and preserves tags, folder assignment, and favorite state.
