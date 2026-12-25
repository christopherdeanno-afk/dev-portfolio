# Database Migration and Evolution Handoff

The current migration logic lives inside storage initialization because it is narrowly tied to the first development-schema identity transition. As migrations grow, move them into an explicit versioned migration subsystem rather than accumulating opaque initialization side effects.

Do not auto-resolve conflicting legacy identity records.
