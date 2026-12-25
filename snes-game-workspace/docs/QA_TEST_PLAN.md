# QA / Test Plan

## Documentation/architecture gates
- scaffold baseline parity;
- Russian Doll universal coverage/navigation;
- current-truth/temporal/supersession audits;
- semantic route validation;
- documentation/TODO/release-blocker audits;
- no unreviewed topology drift;
- Pass 3 readiness workflow audit and unresolved-decision classification.

## First Rust implementation gate
1. pinned Rust toolchain and locked dependency resolution;
2. normal/headless binaries share one runtime/domain core;
3. headless requires no window/audio/Steam/network;
4. exact requested 60 Hz logical tick count;
5. identical inputs -> identical versioned authoritative state hash;
6. state hash excludes presentation/cache/logging;
7. clean/idempotent shutdown and explicit failure exits;
8. `cargo build --locked`;
9. `cargo test --locked`;
10. built executables require no Python runtime.

## Transaction/persistence gates for later phases
- new-game failure never exposes partial loadable slot;
- successful new game reloads identical committed roots;
- load/migration/recovery completes before session activation;
- dungeon first-entry retry cannot create duplicate/floating entry contexts;
- new floor is not gameplay-visible before validation/repair + save commit;
- committed generated artifact retains exact version lineage after update;
- local item state cannot mint authoritative ownership.

## Determinism gates
- stable hash golden vectors;
- xoshiro256++ v1 golden vectors;
- substream derivation vectors;
- iteration-order independence;
- replay state-hash equivalence;
- cross-platform vectors when new targets activate.

## Save/generation gates
- round-trip equality;
- interrupted-write recovery;
- integrity detection;
- backup preservation;
- future-version safe rejection;
- migration backup;
- generated artifact identity stable across reload/update;
- reachability/solvability/fairness/repair;
- shallow/extreme size/performance;
- large seed campaigns with retained failure/repair rates.
