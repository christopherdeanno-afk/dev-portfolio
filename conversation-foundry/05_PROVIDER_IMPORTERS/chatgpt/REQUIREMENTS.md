# Requirements

Pass-01 accepted profile:
- top-level JSON array;
- conversation object with non-empty `id` and object `mapping`;
- mapping nodes with string identity and string/null parent;
- message author role is a non-empty string;
- message content type must be `text`;
- all content parts must be strings;
- unsupported/non-text content must fail closed;
- preserve raw node and conversation records.
