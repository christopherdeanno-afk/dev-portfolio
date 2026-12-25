# Importer Unit Tests

Active coverage now includes:

- controlled synthetic ChatGPT-style minimal/branching parsing;
- malformed top-level structure rejection;
- fail-closed non-text content;
- duplicate resolved-node rejection;
- parent-cycle rejection;
- streamed JSON object arrays across tiny chunk boundaries;
- UTF-8 BOM handling;
- empty arrays;
- trailing comma/garbage, unclosed input, and non-object record rejection.

No test here establishes real ChatGPT export compatibility.
