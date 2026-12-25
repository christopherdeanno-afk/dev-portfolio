# Root Requirements

## Product requirements
1. Commercial-quality late-16-bit/SNES-plus top-down 2D action-adventure with project-owned runtime/gameplay architecture.
2. Rust owns all shipped game runtime logic; Python is development-only.
3. No full general-purpose game engine; thin low-level/platform libraries are allowed behind project interfaces.
4. Approximately 25 major regions, about 25 towns, and 25 associated major dungeons.
5. Each major dungeon supports up to 500 lazily generated persistent floors using the accepted alternating-axis growth rule.
6. Procedural generation is deterministic/versioned, uses shipped content libraries, and validates/repairs required content before commit.
7. Already-generated persistent world content does not silently change across ordinary updates.
8. Player progression remains meaningful: untouched future dungeons adapt only partially; instantiated old content does not chase later power.
9. Revisited floors support grinding, missed secrets, ordinary rewards, and a tunable ultra-rare replay jackpot path.
10. NPC/story generation derives from structured persistent world truth and shipped vocabularies.
11. Secrets are numerous/difficult but logically inferable and validated.
12. Local single-player remains playable offline.
13. Transferable/economically valuable items require authoritative identity/provenance; local saves cannot mint them.
14. Developer store/event/limited-run architecture supports hard supply limits and serial/ownership history when activated.
15. Accessibility, localization, controller/Steam Deck readiness, save recovery/migration, testing, security, and release packaging are base concerns.
16. Development workspace size is unconstrained; player release contains only necessary optimized binaries/assets/platform libraries.

## Pre-code technical contracts
17. Initial Rust implementation is one primary package following the existing `src/` tree; crate splitting requires evidence/review.
18. Simulation runs at 60 fixed ticks/second, independent of presentation refresh.
19. Persistent generation uses versioned canonical BLAKE3 derivation and project-owned xoshiro256++ v1 with golden vectors.
20. Persistent random domains use identity-derived named substreams; unrelated draws cannot perturb each other.
21. Logical tiles are 16x16 pixels; simulation uses deterministic 1/256-pixel fixed-point units.
22. Persistent IDs are stable/namespaced and never depend on mutable filenames/display names/process-randomized hashes.
23. Save serialization is explicit/versioned and independent of Rust memory layout; writes are integrity-checked, recoverable and atomically promoted.
24. Generated artifacts commit only after validation and deterministic repair/regeneration policy succeeds.
25. Background work may prepare data, but authoritative simulation commits state in deterministic order.
26. Expected errors do not depend on panics and must preserve known-good user data.
27. Source assets are normalized through the asset pipeline; collision/gameplay semantics are metadata-driven, not inferred from artwork.
28. Every activated subsystem defines machine-verifiable acceptance tests before it can be declared verified.

## Architecture requirements
- File tree remains topology authority.
- Existing semantic owners are used before new managed topology.
- Scaffold presence is never implementation evidence.
- Every pass reconciles tests/evidence/current truth/handoff/Russian Doll.


## Pass 3 transaction/readiness contracts
29. New-game creation is transactional; no loadable/playable save exists before generated roots validate and initial persistence commits.
30. Load/migration/recovery completes before loaded state becomes authoritative.
31. Dungeon first-entry adaptation freezes once per dungeon/save; later player progression does not rewrite the baseline.
32. Newly generated floors validate/repair and persist before gameplay activation; committed floors load without silent regeneration.
33. Every committed generated artifact records exact generator/content/schema lineage and deterministic identity inputs.
34. Local gameplay item identity and authoritative economy identity are separate; local save state cannot promote/mint external authority.
35. Future uninstantiated content after updates uses explicit compatibility/version selection recorded at commit.
36. Third-party asset pack paths/filenames are source/provenance metadata only; project-owned stable asset IDs are runtime/content identity.
37. Canonical deterministic state hashes exclude presentation/cache/logging and are explicitly versioned.
38. Shutdown quiesces new authoritative mutations before final persistence/resource teardown.
