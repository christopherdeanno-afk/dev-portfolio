# Scenario Matrix - Reviewer Seed Data

## Core scenarios

1. create record with valid actorId
2. reject create when actorId missing
3. list records after creation
4. update status to in_review
5. update status to resolved
6. reject invalid status
7. return 404 for unknown record id

## Compliance scenarios

- verify records include timestamps
- verify status transitions logged in evidence
- verify docs updated with each change (doc-sync rule)

