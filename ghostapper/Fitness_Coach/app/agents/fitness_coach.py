"""
LEGACY MODULE (INTENTIONALLY INACTIVE)
=====================================

This file is preserved only as a compatibility stub.

Why this exists:
- Older docs referenced `app/agents/fitness_coach.py`.
- The active implementation lives in `app/agents/fitness_coach_v2.py`.
- A previous partial archival edit left this file syntactically invalid.

Guarantee:
- This module is not imported by runtime entry points.
- It contains no executable coaching logic.
"""

from __future__ import annotations


def legacy_notice() -> str:
    """Return a human-readable pointer to the active agent module."""
    return (
        "Legacy agent module preserved for reference only. "
        "Use app/agents/fitness_coach_v2.py for active behavior."
    )

