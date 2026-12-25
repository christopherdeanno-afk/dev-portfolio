# Causal Coherence v4 Update Instructions

## What this zip is

This is a v4 update package for an already-open Causal Coherence Manuscript Workbench, especially a workbench that already contains the received `v2.1` proof attempt files.

It preserves the independent Codex proof attempts and adds the merged v4 synthesis.

## Where to copy the files

Copy the folder contents into the root of the open workbench, preserving the relative paths.

The proof files belong here:

`01_project_control/02_page_numbered_working_manuscript/03_current_synthesis_and_navigation/04_rebuilt_master_derivative_work/05_strict_derivation_derivative_work/06_proofs_rebuttals_and_status_maps/07_qcd_cosmology_closure_derivative_work/qcd_horizon_closure_files/`

The verification report belongs here:

`reports/`

## Files added by this package

- `CAUSAL_HORIZON_BETA_4PI_INDEPENDENT_PROOF_ATTEMPT_2026-06-15.md`
- `CAUSAL_BARYON_ALPHA_SIX_DIRECTED_BURDEN_INDEPENDENT_PROOF_ATTEMPT_2026-06-15.md`
- `CAUSAL_COHERENCE_INDEPENDENT_PROOF_ATTEMPT_INDEX_2026-06-15.md`
- `CAUSAL_COHERENCE_V4_MERGED_PROOF_SYNTHESIS_2026-06-15.md`
- `CAUSAL_COHERENCE_V4_PROOF_LINEAGE_COMPARISON_AND_AI_INSTRUCTIONS_2026-06-15.md`
- `VERIFY_AFTER_V4_MERGED_PROOF_SYNTHESIS.md`

## After copying

From the workbench root, run:

```bash
python3 tools/russian_doll.py fullpass
python3 tools/russian_doll.py verify
```

## How to read and grade

Read in this order:

1. `CAUSAL_COHERENCE_V2_1_PROOF_ATTEMPT_INDEX.md`
2. `CAUSAL_COHERENCE_INDEPENDENT_PROOF_ATTEMPT_INDEX_2026-06-15.md`
3. `CAUSAL_COHERENCE_V4_PROOF_LINEAGE_COMPARISON_AND_AI_INSTRUCTIONS_2026-06-15.md`
4. `CAUSAL_COHERENCE_V4_MERGED_PROOF_SYNTHESIS_2026-06-15.md`
5. the two beta proof files
6. the two alpha proof files

Grade the v4 merge on these questions:

1. Does it preserve the external v2.1 formal theorem framing?
2. Does it preserve the independent beta energy-dilution derivation?
3. Does it preserve the external three-body phase-neutrality argument?
4. Does it preserve the independent neighboring-count pressure tests?
5. Are the remaining proof burdens stated honestly?
6. Are there contradictions between v2.1, the independent attempts, and v4?

Use this status language unless you find a contradiction:

`v4 is a convergent conditional proof package, not a final derivation from P0 alone.`
