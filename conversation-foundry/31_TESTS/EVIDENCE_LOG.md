# Tests Evidence Log

Pass 05 raw closure output is retained at `36_EVIDENCE_AND_AUDIT/pass_05_command_logs/PASS_05_PRODUCT_TESTS.txt`.

Pass 05 adds:

- canonical fresh-target reconstruction tests;
- exact logical-state and byte-identical re-export round trip;
- semantic-invalid-but-rehashed archive rejection;
- folder-cycle rejection;
- existing-target no-mutation refusal;
- canonical-import provenance behavior;
- empty canonical library reconstruction;
- CLI reconstruction;
- generated 500-conversation / 1,500-message destruction-before-reconstruction campaign.

Final closure reports **24 test files / 67 tests / 0 failed files**. `ResourceWarning` is promoted to failure in the closure harness.

`tools/test_navigation_integrity.py` is user-deferred and is not part of Pass 05 results.


## Pass 06

Pass 06 closure reports **26 test files / 75 tests / 0 failed files** with `ResourceWarning` promoted to failure. New coverage includes all observed real-export content projections, direct ZIP ingestion, ambiguous ZIP refusal, unknown rich-content fail-closed behavior, 1,800-node non-recursive traversal, ZIP import-to-search integration, and mature-library no-rehash fast-path behavior.

`tools/test_navigation_integrity.py` remains user-deferred and is not part of Pass 06 results.


## Pass 07

Pass 07 closure reports **29 test files / 89 tests / 0 failed tests** with `ResourceWarning` promoted to failure. New coverage includes human Vault layout/projection, universal asset preservation/identity/locations, common-file extraction/search, binary preservation without fake extraction, signature precedence, invalid-link cleanup, oversized extraction deferral, malformed extraction preservation, hostile EPUB expanded-member limits, cloud-hook nonimplementation, Vault CLI, and managed-asset backup/restore.

`tools/test_navigation_integrity.py` remains user-deferred and is not part of Pass 07 results.


## Pass 08

Pass 08 closure reports **33 test files / 104 tests / 0 failed files**. New coverage is summarized in `36_EVIDENCE_AND_AUDIT/PASS_08_DESKTOP_INTEGRATION_FOUNDATION_EVIDENCE.md`.

Pass 09.5 regression assurance: private tooling/docs changed only; complete retained product/development suite rerun file-by-file with `ResourceWarning` promoted to failure: **33 files / 104 tests / 0 failed files / 0 timeouts / PASS**. The navigation-integrity regression is separate private-tooling evidence and is not included in that 104-test total.
