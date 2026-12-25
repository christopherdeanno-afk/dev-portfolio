# Adaptive Interface Synthesis — Owner-Confirmed Vision

## Status

**OWNER CONFIRMED — 2026-08-06**

Adaptive Interface Synthesis is a wrapper factory. A user supplies an existing program. The system preserves the original, discovers the program's operational surface, constructs provenance-aware facts, proposes and tests bounded interaction rules, synthesizes an adapter and GUI around the program, and repairs the wrapper when verification shows that the wrapper does not match reality. The original program remains untouched.

The internal synthesis factory and the generated customer wrapper are separate products. Discovery evidence, mutation history, Russian Doll infrastructure, private research, and internal diagnostics remain inside the development workspace. A customer package contains only the authorized original, capability model, selected rules, generated adapter, GUI runtime, launchers, documentation, and verification receipts required to run that wrapper.

## Non-Negotiable Design Intent

- Preserve immutable originals and chain-of-custody evidence before analysis or execution.
- Separate observed, inferred, verified, contradicted, restricted, and unknown facts.
- Treat generated rules and GUI changes as provisional until independently checked.
- Use bounded probes with explicit authorization, timeouts, retained output, and stop conditions.
- Fail closed on unsafe, ambiguous, dynamic, unsupported, or unverified behavior.
- Never convert structural presence, generated text, or a passing syntax check into a broader capability claim.
- Keep the original program untouched; mutate the wrapper and its model instead.
- Strip all Russian Doll and private development material from customer packages.

## Development Strategy

Preserve broad architecture, but earn support one bounded class at a time. PASS 01 begins with trusted, single-file Linux Python `argparse` programs whose parser is statically recognizable and falls within a deliberately small grammar.
