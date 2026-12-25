# Porkbun DNS

## MVP goal

Point the domain or subdomain to the website endpoint once the RunPod public URL strategy is decided.

## Important clarification

Porkbun domain registration is separate from email hosting.

## Email for MVP

Use the configured Gmail address on the contact/support pages. Do not block website launch on domain email.

## Future DNS records

Future domain email may require:

- MX
- SPF TXT
- DKIM TXT
- DMARC TXT

Do not add fake records. Add them only when a real mail provider or server is chosen.
