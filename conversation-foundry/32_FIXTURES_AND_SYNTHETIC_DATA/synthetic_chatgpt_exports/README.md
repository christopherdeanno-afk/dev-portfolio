# Synthetic ChatGPT-Style Exports

Controlled development fixtures only. They are designed to exercise explicit parser behavior and must never be represented as captured real provider exports.

Active permanent fixtures:

- `minimal/` — one linear text conversation with unknown raw fields retained;
- `branching/` — one branching mapping with two assistant siblings.

Pass 02 also generates larger/malformed sources dynamically inside tests rather than storing bulky generated data in the workspace.
