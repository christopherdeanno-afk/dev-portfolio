# Causal Coherence v4 Proof Lineage Comparison and AI Instructions

## Purpose

This file compares the received external `v2.1` proof attempts with the independent Codex proof attempts and gives another AI explicit instructions for adding the v4 update to an open workbench.

---

# Part I. What Was Preserved

## External v2.1 lineage

The following received files are preserved unchanged:

- `CAUSAL_HORIZON_BETA_4PI_PROOF_ATTEMPT_V2_1.md`
- `CAUSAL_BARYON_ALPHA_SIX_DIRECTED_BURDEN_PROOF_ATTEMPT_V2_1.md`
- `CAUSAL_COHERENCE_V2_1_PROOF_ATTEMPT_INDEX.md`

## Independent Codex lineage

The following independent files are preserved unchanged:

- `CAUSAL_HORIZON_BETA_4PI_INDEPENDENT_PROOF_ATTEMPT_2026-06-15.md`
- `CAUSAL_BARYON_ALPHA_SIX_DIRECTED_BURDEN_INDEPENDENT_PROOF_ATTEMPT_2026-06-15.md`
- `CAUSAL_COHERENCE_INDEPENDENT_PROOF_ATTEMPT_INDEX_2026-06-15.md`

## Merged v4 synthesis

The merged best-current proof file is:

- `CAUSAL_COHERENCE_V4_MERGED_PROOF_SYNTHESIS_2026-06-15.md`

---

# Part II. Comparison Summary

## `beta = 4pi`

The external `v2.1` beta proof is stronger as a formal conditional theorem.

It cleanly factors:

`beta = a b / d`

with:

- `a = 4pi`,
- `b = 2pi`,
- `d = 2pi`.

The independent Codex beta proof is stronger as a compact direct derivation.

It uses:

`epsilon_Lambda = epsilon_c / N_dir`

with:

- `epsilon_Lambda = hbar c / (2pi R_Lambda)`,
- `epsilon_c = hbar c / (4pi L_c)`,
- `N_dir = 2pi L_c^2 / l_P^2`.

This directly gives:

`R_Lambda = 4pi L_c^3 / l_P^2`.

Best merge:

Use the external proof as the theorem frame and the independent proof as the direct derivation/sanity check.

Remaining weak point:

`b = 2pi` still needs a formal causal-register derivation.

## `alpha^2 = 6`

The external `v2.1` alpha proof is stronger on why the first stable baryonic patch is three-body.

It uses the three-slot phase cancellation:

`1 + exp(2pi i / 3) + exp(4pi i / 3) = 0`.

The independent Codex proof reaches the same directed graph count:

`N_burden = n(n - 1) = 3(2) = 6`.

It is useful because it pressures nearby counts:

- `5` undercounts by removing one required retarded arrow,
- `7` overcounts unless a new independent register is defined.

The external proof pressures:

- `3` as an instantaneous undirected undercount,
- `9` as a self-pair overcount.

Best merge:

Use the external three-body/phase-neutrality argument, then include all neighboring-count pressure tests: `3`, `5`, `7`, and `9`.

Remaining weak point:

The equality between one directed retarded edge and one Bridge/coherence burden still needs formal operator/action support.

---

# Part III. Current Scientific Status

The two lineages do not contradict each other.

They converge strongly.

The best current label is:

`convergent conditional proof package`.

Do not label this as a final proof from `P0` alone.

The correct next research targets are:

1. derive `b = 2pi` from explicit causal-register/operator counting,
2. derive `alpha^2 = N_burden` from the Bridge load definition rather than treating it as an interpretive identity,
3. audit the `H_Lambda` unit convention before publication.

---

# Part IV. Instructions For Another AI

You are receiving a v4 update package for the Causal Coherence Manuscript Workbench.

Add the files in this update zip to the same relative path inside your open workbench:

`01_project_control/02_page_numbered_working_manuscript/03_current_synthesis_and_navigation/04_rebuilt_master_derivative_work/05_strict_derivation_derivative_work/06_proofs_rebuttals_and_status_maps/07_qcd_cosmology_closure_derivative_work/qcd_horizon_closure_files/`

Do not overwrite the original v2.1 proof attempt files unless the incoming file has the exact same name and byte-for-byte content.

After copying the files, run the Russian Doll system from the project root:

```bash
python3 tools/russian_doll.py fullpass
python3 tools/russian_doll.py verify
```

Then read these files in this order:

1. `CAUSAL_COHERENCE_V2_1_PROOF_ATTEMPT_INDEX.md`
2. `CAUSAL_COHERENCE_INDEPENDENT_PROOF_ATTEMPT_INDEX_2026-06-15.md`
3. `CAUSAL_COHERENCE_V4_PROOF_LINEAGE_COMPARISON_AND_AI_INSTRUCTIONS_2026-06-15.md`
4. `CAUSAL_COHERENCE_V4_MERGED_PROOF_SYNTHESIS_2026-06-15.md`
5. the two beta proof attempt files
6. the two alpha proof attempt files

Your task is to grade the merged v4 synthesis against the preserved lineages.

Specifically answer:

1. Does the v4 synthesis preserve the best formal theorem framing from the external v2.1 attempt?
2. Does it preserve the independent direct beta energy-dilution derivation?
3. Does it preserve the external three-body phase-neutrality argument?
4. Does it preserve the independent neighboring-count pressure tests?
5. Are the remaining proof burdens honestly stated?
6. Are there any contradictions between v2.1, the independent attempts, and the merged v4 synthesis?

Grade only the proof quality, not Deanno's authorship or project format.

Use this status language unless you find a contradiction:

`v4 is a convergent conditional proof package, not a final derivation from P0 alone.`
