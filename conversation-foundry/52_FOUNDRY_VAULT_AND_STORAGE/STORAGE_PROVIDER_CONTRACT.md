# Storage Provider Contract

The asset model addresses logical assets independently from providers. Providers expose capabilities for resolving/opening/stat/verification/materialization behavior without leaking provider-specific APIs into asset identity.

Pass 07 implements local managed storage and local external references. Remote/provider entries are registry hooks marked `implemented=false`; they must remain incapable of accidental network behavior until separately built and verified.

Future implementations may support reference-only, cache-on-demand, mirror, or import/managed-copy policies, but those policies require explicit integrity, availability, authentication, conflict, and privacy contracts before support claims.
