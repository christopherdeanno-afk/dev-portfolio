# Conversation Foundry Product Source QA Test Plan

For every source change:

1. compile `51_PRODUCT_SOURCE/src`;
2. run all current `31_TESTS/**/test_*.py`;
3. run active private developer-tool tests when relevant;
4. promote `ResourceWarning` during closure;
5. retain static dependency-surface checks;
6. exercise changed CLI surfaces;
7. for recovery changes, verify tamper refusal and fresh-target parity;
8. capture evidence under `36_EVIDENCE_AND_AUDIT/`;
9. refresh/verify/doctor Russian Doll before pass archive closure;
10. independently extract and retest the immutable ZIP.

Real-provider compatibility requires generation-specific private/sanitized real-export evidence; Pass 06 verifies one old dump only. `tools/test_navigation_integrity.py` is user-deferred for Pass 06 and must not receive an invented result.
