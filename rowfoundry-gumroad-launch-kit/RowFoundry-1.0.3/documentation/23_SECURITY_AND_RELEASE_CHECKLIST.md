# Security and Release Checklist

> **STATUS: PARTIAL — LOCAL DEVELOPMENT CONTROLS AND A GUMROAD BUYER POLICY PACK EXIST**

## DONE

- [x] Loopback browser binding by default.
- [x] Explicit danger opt-in for non-loopback binding.
- [x] CSRF token on state-changing browser forms.
- [x] Same-origin and Host validation for browser writes.
- [x] `nosniff`, frame-denial, referrer, and content-security headers.
- [x] Generated object names and managed storage paths.
- [x] Attachment size/extension/MIME policy and supported-image signatures.
- [x] SHA-256 attachment and backup verification.
- [x] Streamed browser file transfer with bounded development limits.
- [x] Backup definition identity and rollback-oriented restore recovery.
- [x] Tests for confirmed failure and request-security boundaries.
- [x] Exact release manifest and checksum verification.

## PARTIAL

- MIME checks are not malware scanning.
- Filesystem/database coordination uses compensation, not a native shared transaction.
- CSRF/origin/host checks protect a local browser workflow; they do not identify users.
- Remote binding is possible by explicit operator choice but remains unauthenticated.
- Security behavior is automated-test covered but has not received a formal external review.

## NOT FINISHED

- [ ] Authentication, sessions, password policy, or identity provider integration
- [ ] Authorization, ownership, roles, or tenant isolation
- [ ] TLS and production server deployment
- [ ] Rate limiting and abuse controls
- [ ] Malware scanning and quarantine
- [ ] Encryption/key-management policy
- [ ] Audit identity and tamper-resistant logs
- [ ] Dependency/security scanning evidence
- [ ] Threat model and penetration test
- [ ] Incident response and vulnerability-disclosure process
- [ ] Windows and macOS buyer-flow validation

## NEXT

Keep the browser local. The buyer license, refund, privacy, and support terms
are included under `licenses/`; do not market the current controls as
production web security.
