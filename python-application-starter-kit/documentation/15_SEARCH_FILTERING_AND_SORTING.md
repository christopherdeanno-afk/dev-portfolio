# 15 — Search, Filtering, Sorting, and Pagination

> **STATUS: WORKING BASIC IMPLEMENTATION**

`list ENTITY` supports:

- `--search TEXT`: case-insensitive SQL `LIKE` across searchable text-like fields
- `--filter FIELD=VALUE`: repeatable exact filters
- `--sort FIELD`
- `--desc`
- `--limit 1..1000`
- `--offset 0+`

This is not full-text ranking. The browser UI exposes basic search and up to 200 visible results; saved views, compound operators, ranges, report queries, and browser page navigation are not implemented.
