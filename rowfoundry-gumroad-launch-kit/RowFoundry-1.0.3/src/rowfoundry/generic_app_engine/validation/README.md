# Validation

> **STATUS: WORKING RECORD AND RELATIONSHIP VALUE NORMALIZATION**

Normalizes declared field types, required values, defaults, choices, lists, dates, datetimes, emails, URLs, booleans, numbers, and relationship target-key values.

Cross-entity relationship declarations are validated by the configuration loader. Target existence is validated by repositories and enforced again by SQLite. Arbitrary business rules and computed expressions are not implemented.
