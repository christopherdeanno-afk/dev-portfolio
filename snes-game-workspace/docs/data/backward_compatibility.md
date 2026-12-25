# Backward Compatibility

Backward compatibility prioritizes the player's persistent world identity over forcing old saves through the newest generator.

Supported old saves must either:
- retain historical generator/content compatibility sufficient to reproduce old artifacts;
- load stored snapshots where regeneration is unsafe;
- or run explicit tested migration preserving equivalent gameplay identity/state.

Already-generated content never silently becomes a new random result. Historical fixtures remain in compatibility tests.
