# Tests Implementation Plan

Continue expanding tests in the physically reserved subsystem folders as capabilities activate. Preserve earlier verification purposes when semantics intentionally change rather than deleting tests merely because implementation evolved.

Pass 04 activates:

1. canonical ownership-export unit and CLI verification;
2. recovery-backup archive verification and tamper rejection;
3. fresh-target restore parity;
4. restored source-custody hash/readonly checks;
5. restored organization parity;
6. derived FTS rebuild/currentness after restore;
7. existing-target fail-closed restore behavior;
8. larger synthetic recovery campaign evidence.

Next provider-independent verification should target canonical logical import and archive round-trip reconstruction without depending on the recovery database snapshot. If sanitized real ChatGPT export evidence arrives first, provider compatibility testing takes priority.
