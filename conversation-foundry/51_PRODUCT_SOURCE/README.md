# Product Source

Executable product source through Pass 08 lives in `src/conversation_foundry/`.

Pass 07 activates the Foundry Vault/universal asset layer: asset models, file-type detection, bounded extractors, storage-provider contracts, Vault layout, asset registry/search, and regenerable conversation projections. The PDF extractor declares `pypdf>=5.9,<6`; the product source is no longer stdlib-only.

Remote/cloud connectors remain capability hooks only and must not be presented as implemented. Canonical ownership export v1 still excludes assets/Vault bytes.

Pass 08 modules add `desktop_contracts.py`, `sidecar_protocol.py`, `desktop_api.py`, and `sidecar_server.py`. These form the tested backend desktop boundary.
