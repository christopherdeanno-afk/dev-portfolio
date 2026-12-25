# Floor Growth Rules

Baseline dimensions:
- Floor 1: 80 x 80 tiles
- Floor 2: 85 x 80
- Floor 3: 85 x 85
- Floor 4: 90 x 85
- Floor 5: 90 x 90

For floor `f >= 1`:
`width = 80 + 5 * ceil((f - 1) / 2)`
`height = 80 + 5 * floor((f - 1) / 2)`

At extreme depth, implementation may need chunked generation/activation/storage. This dimensional rule is an accepted design baseline but remains tunable only through explicit design change control.
