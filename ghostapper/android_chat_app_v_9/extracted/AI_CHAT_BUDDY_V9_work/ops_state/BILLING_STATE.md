# BILLING STATE

Status: NOT_CONFIGURED.

Android BillingRepository now connects to Play Billing, queries ProductDetails, and launches purchases when products are returned by Play Console.

Backend `/api/billing/verify` exists but server-side Google Play Developer API verification remains NOT_IMPLEMENTED until service account/config is supplied and implemented.

No fake entitlement is granted.
