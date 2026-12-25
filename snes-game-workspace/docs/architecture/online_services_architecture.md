# Online Services Architecture

Online services are optional capabilities around an offline-first game. Clients require connectivity only for operations that genuinely depend on remote authority: authentication for remote features, authoritative inventory, trading, marketplace, purchases, event/catalog synchronization where needed, telemetry by consent, and optional cloud features.

Network code requires retry/backoff, offline queues only where semantically safe, idempotency for transactions, versioned API contracts, secure authentication/authorization, rate limits, auditability, and explicit failure behavior. Network failure must not corrupt local world progress.
