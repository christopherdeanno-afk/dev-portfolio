# Custom Runtime Boundary

## Owned by the project
The project owns the main loop, game state, renderer policy, tile/sprite systems, camera, animation, collision, entity behavior, combat, content model, procedural generation, save semantics, validation, UI behavior, progression, difficulty, and gameplay rules.

## Allowed dependencies
A dependency is acceptable when it supplies a narrow infrastructure capability better treated as a library than recreated: SDL3-class platform access, image/audio decoding, font rasterization, compression, cryptography, HTTP/TLS, serialization helpers, database clients for services, test/profiling tools, and platform SDKs such as Steamworks.

## Not allowed
- Replacing the project architecture with Unity, Unreal, Godot, GameMaker, or another full engine.
- Allowing a low-level library to become the owner of gameplay semantics.
- Shipping Python because development tooling happens to use Python.
- Growing a general-purpose internal engine for hypothetical unrelated games.

The runtime should remain specialized for this game's late-16-bit/SNES-plus 2D requirements.
