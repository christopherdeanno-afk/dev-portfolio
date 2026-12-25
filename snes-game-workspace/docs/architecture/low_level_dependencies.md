# Low-Level Dependency Policy

Dependencies are evaluated by capability, release size, platform support, license, maintenance health, deterministic impact, security surface, and ease of replacement.

Preferred categories include: platform/window/input/audio access, graphics API access, compact image/audio codecs, font rasterization, compression, cryptography/TLS, Steam SDK integration, and development-only testing/profiling tools.

Every shipping dependency must have a recorded owner, license, version policy, update policy, and justification in `third_party/`. Development-only dependencies must not leak into the player runtime package.
