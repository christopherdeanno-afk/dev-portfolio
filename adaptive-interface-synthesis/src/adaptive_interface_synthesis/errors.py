"""Typed fail-closed errors for the synthesis pipeline."""

from __future__ import annotations


class AISError(Exception):
    """Base error for expected, user-actionable pipeline failures."""

    code = "AIS_ERROR"

    def __init__(self, message: str, *, details: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.details = details or {}


class IntakeRejected(AISError):
    code = "INTAKE_REJECTED"


class UnsupportedProgram(AISError):
    code = "UNSUPPORTED_PROGRAM"


class DiscoveryError(AISError):
    code = "DISCOVERY_ERROR"


class VerificationError(AISError):
    code = "VERIFICATION_ERROR"


class PackagingError(AISError):
    code = "PACKAGING_ERROR"
