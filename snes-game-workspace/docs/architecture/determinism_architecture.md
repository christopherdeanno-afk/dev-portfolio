# Determinism Architecture

Determinism is a contract for persistent generation, save recovery, replay/debugging, and automated tests. It is not assumed magically from using a seeded RNG.

Requirements include stable seed derivation, named RNG streams, stable hashing, deterministic iteration/order where outcomes depend on it, versioned algorithms, deterministic repair/fallback choices, state hashes for replay diagnostics, and explicit treatment of floating-point/platform-sensitive behavior.

Existing generated worlds remain stable even when newer generator versions are introduced.
