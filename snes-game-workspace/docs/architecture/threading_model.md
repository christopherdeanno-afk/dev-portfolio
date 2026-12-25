# Threading Model

## Authoritative simulation
Gameplay world mutation is single-writer and deterministically ordered. Initially the simulation may run on the application/main thread.

## Permitted background work
Background workers may do isolated/pure work such as:
- asset I/O/decode/decompression;
- uncommitted generation candidate construction;
- pathfinding against immutable snapshots;
- compression/checksums;
- telemetry/crash upload;
- network/service requests.

## Commit rule
Background tasks never directly mutate authoritative gameplay state. Results return through bounded typed messages/results and are validated/committed by the simulation owner at deterministic boundaries.

Worker completion order cannot choose persistent world outcomes. Generation requests carry stable identities/seeds; commit order follows deterministic request sequence/keys, not fastest-worker wins.

## Ownership
Immutable definitions/assets may be shared. Mutable world state has one owner. Cancellation/shutdown is explicit. No worker retains unversioned references into mutable world state.

## Verification
Where background parallelism is added, headless tests compare single-worker and multi-worker preparation modes and require identical committed state hashes.
