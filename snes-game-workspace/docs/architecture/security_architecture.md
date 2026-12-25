# Security Architecture

Trust boundaries are explicit. Local single-player state is user-controlled and therefore not trusted to create externally valuable assets. Remote services authenticate users, authorize operations, validate item ownership and supply, prevent duplicate/forged issuance, record audit history, and reconcile transactions.

Security work includes threat modeling, secrets/key management, dependency/supply-chain review, save tamper assumptions, replay/idempotency protection, rate limiting, fraud signals, incident response, backups, and rollback. Security controls must not pretend local offline gameplay can be made secret from the player who owns the machine.
