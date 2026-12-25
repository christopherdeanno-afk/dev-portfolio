# Memory Model

Rust ownership makes lifetime/mutation boundaries explicit. A 500-floor-capable dungeon does not mean 500 floors or every tile/entity stay resident.

## Spatial representation
- tile coordinates: signed integer grid;
- world positions: fixed-point 1/256 logical pixel;
- tile size: 16x16 logical pixels;
- extreme floors use chunk-aware storage/activation;
- dormant areas retain compact persistent data while active runtime entities exist only near relevant simulation space.

Final chunk dimensions/streaming radius remain benchmark-driven.

## Definitions/assets
Immutable definitions and processed assets are shared/cached. Runtime instances hold stable IDs/handles rather than duplicating definitions. Resource handles detect stale generation/version where reload/unload exists.

## Allocation
Avoid per-tick/frame heap churn in hot paths. Custom allocators/unsafe optimizations require profiling evidence. Validate generated/save/network counts before allocation.

## Numeric safety
Coordinate arithmetic uses wider intermediates and explicit checked/saturating policy where overflow could corrupt state.

## Measurement
Benchmarks must cover shallow, representative mid-depth and extreme floor dimensions before final memory budgets are frozen.
