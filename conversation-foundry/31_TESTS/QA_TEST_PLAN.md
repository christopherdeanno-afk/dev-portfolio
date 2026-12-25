# Tests QA Test Plan

Pass 04 closure sequence:

1. compile `51_PRODUCT_SOURCE/src`;
2. discover/run every current `31_TESTS/**/test_*.py`;
3. run active private developer-tool tests;
4. promote `ResourceWarning` to failure;
5. retain raw harness output;
6. run export/backup/restore CLI exercises;
7. retain the larger synthetic destruction/recovery campaign;
8. refresh/verify/doctor Russian Doll separately;
9. independently extract and retest the final ZIP.

`tools/test_navigation_integrity.py` is deliberately **not run** in Pass 04 because the user explicitly deferred it. It receives no PASS or FAIL result.
