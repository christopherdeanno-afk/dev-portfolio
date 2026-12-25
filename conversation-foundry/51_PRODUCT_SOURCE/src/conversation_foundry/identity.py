"""Deterministic identity and exact-record fingerprint helpers.

Pass 03 deliberately implements only bounded provider/source identifier identity
and exact canonicalized source-record equivalence.  Changed-record merge/version
semantics remain fail-closed until a later evidence-backed contract exists.
"""

from __future__ import annotations

import hashlib
import uuid

_IDENTITY_NAMESPACE = uuid.UUID("3d781352-59a7-4ed6-89e2-5b3aa02e8475")


def conversation_identity_id(provider: str, source_conversation_id: str) -> str:
    if not provider:
        raise ValueError("provider must be non-empty")
    if not source_conversation_id:
        raise ValueError("source_conversation_id must be non-empty")
    return str(
        uuid.uuid5(
            _IDENTITY_NAMESPACE,
            f"conversation-identity:{provider}:{source_conversation_id}",
        )
    )


def source_record_sha256(source_record_json: str) -> str:
    return hashlib.sha256(source_record_json.encode("utf-8")).hexdigest()
