# Release Architecture

Player release is assembled from verified runtime artifacts, not copied from the development workspace.

## Inputs
Optimized/stripped native executable(s), required platform libraries, processed content/asset/audio/font/shader bundles, platform/Steam metadata, required redistributable notices/licenses.

## Excluded by default
Rust/Python source, Cargo target trees, raw source art, tests, fixtures, experiments, internal/admin docs, generated reports, profiling traces, private credentials and debug symbols.

## Reproducibility
Pinned Rust toolchain, committed lockfile, versioned content/asset manifests, build manifest with source/dependency/content hashes and build profile, deterministic packaging order where practical, release checksums.

Release optimization settings are benchmark-selected rather than assumed.
