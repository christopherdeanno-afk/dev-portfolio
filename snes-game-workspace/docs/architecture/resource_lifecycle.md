# Resource Lifecycle

## Resource classes
Immutable content definitions, textures/atlases/tilesets/fonts/shaders, audio banks/streams, active world chunks/entities, generated persistent artifacts, and optional remote/platform resources.

## Lifecycle
1. acquire/validate metadata;
2. decode/prepare where possible outside authoritative mutation;
3. create device/backend resource through its owner;
4. publish typed handle only after success;
5. keep backend pointers private to owner modules;
6. unload/reload invalidates stale handles by generation/version;
7. shutdown releases dependents before platform/device teardown.

Missing optional assets may use explicitly declared fallback assets. Missing required assets/content fail validation/load; they do not silently substitute random content that changes persistent identity.

Development hot reload may exist, but cannot silently alter committed persistent gameplay identity.
