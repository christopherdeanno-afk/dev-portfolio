# Causal Coherence v4 Merged Proof Synthesis

## Status

This is the v4 merged proof synthesis built from two preserved proof lineages:

1. the received external `v2.1` proof attempt files,
2. the independent Codex proof attempt files written against the local `v.3` workbench.

This file does not replace either lineage.

It extracts the strongest parts of both and states the current best conditional proof package for:

- `beta = 4pi`,
- `alpha^2 = 6`,
- the resulting QCD-to-horizon closure.

This is still not a final derivation from `P0` alone. It is the strongest current conditional derivation inside the causal-coherence framework.

---

# Part I. Preserved Inputs

## External v2.1 proof attempt files

The received proof attempts are preserved unchanged as:

- `CAUSAL_HORIZON_BETA_4PI_PROOF_ATTEMPT_V2_1.md`
- `CAUSAL_BARYON_ALPHA_SIX_DIRECTED_BURDEN_PROOF_ATTEMPT_V2_1.md`
- `CAUSAL_COHERENCE_V2_1_PROOF_ATTEMPT_INDEX.md`

## Independent Codex proof attempt files

The independent proof attempts are preserved unchanged as:

- `CAUSAL_HORIZON_BETA_4PI_INDEPENDENT_PROOF_ATTEMPT_2026-06-15.md`
- `CAUSAL_BARYON_ALPHA_SIX_DIRECTED_BURDEN_INDEPENDENT_PROOF_ATTEMPT_2026-06-15.md`
- `CAUSAL_COHERENCE_INDEPENDENT_PROOF_ATTEMPT_INDEX_2026-06-15.md`

The convergence between these two lineages is itself evidence: both attempts found the same load-bearing structure and the same remaining weak points.

---

# Part II. Merged `beta = 4pi` Proof

## Target

The horizon closure branch has the form:

`R_Lambda = beta L_c^3 / l_P^2`.

The desired branch is:

`beta = 4pi`.

## General factorization

Let:

- `a` be the micro coherence update path factor,
- `b` be the coherent patch register multiplicity factor,
- `d` be the macro horizon phase-temperature factor.

Define:

`k_B T_c = hbar c / (a L_c)`,

`k_B T_Lambda = hbar c / (d R_Lambda)`,

and:

`N_c^eff = b L_c^2 / l_P^2`.

The dilution rule is:

`T_Lambda = T_c / N_c^eff`.

Substitution gives:

`hbar c / (d R_Lambda) = [hbar c / (a L_c)] [l_P^2 / (b L_c^2)]`.

Cancel `hbar c`:

`1 / (d R_Lambda) = l_P^2 / (a b L_c^3)`.

Therefore:

`R_Lambda = (a b / d) L_c^3 / l_P^2`.

So:

`beta = a b / d`.

## Factor assignments

### Macro horizon factor

The late vacuum horizon is treated as a real Lorentzian causal screen with phase-cycle time:

`tau_Lambda = 2pi R_Lambda / c`.

Therefore:

`epsilon_Lambda = hbar / tau_Lambda = hbar c / (2pi R_Lambda)`.

So:

`d = 2pi`.

### Micro coherence update factor

A stable micro patch is not one-way propagation.

Stable causal coherence requires a returned compatibility update, because the theory denies an instantaneous shared present between separated endpoints.

The minimal return-closed phase update time is:

`tau_c = 4pi L_c / c`.

Therefore:

`epsilon_c = hbar / tau_c = hbar c / (4pi L_c)`.

So:

`a = 4pi`.

### Coherent register multiplicity factor

The one-screen Bridge-cell count is:

`N_single = A_c / (4 l_P^2) = pi L_c^2 / l_P^2`.

But stable retarded relation is not undirected. A fully coherent patch must maintain both directed/conjugate causal records:

- outward retarded relation,
- return/conjugate closure relation.

Therefore the effective directed register count is:

`N_dir = 2 N_single = 2pi L_c^2 / l_P^2`.

So:

`b = 2pi`.

## Direct energy-dilution derivation

Use:

`epsilon_Lambda = epsilon_c / N_dir`.

Substitute:

`hbar c / (2pi R_Lambda) = [hbar c / (4pi L_c)] / [2pi L_c^2 / l_P^2]`.

The right side is:

`hbar c l_P^2 / (8pi^2 L_c^3)`.

Cancel `hbar c`:

`1 / (2pi R_Lambda) = l_P^2 / (8pi^2 L_c^3)`.

Solve:

`2pi R_Lambda = 8pi^2 L_c^3 / l_P^2`.

Therefore:

`R_Lambda = 4pi L_c^3 / l_P^2`.

So:

`beta = 4pi`.

## Conditional theorem

If:

1. the late vacuum horizon uses real Lorentzian phase-cycle time,
2. a stable micro coherence patch requires reciprocal closed retarded update,
3. the fully formed coherent patch register is bidirectional rather than one-sided,

then:

`beta = (4pi)(2pi)/(2pi) = 4pi`.

## Remaining hard point

The strongest remaining attack surface is:

`b = 2pi`.

The next formal proof target is to derive the bidirectional coherent-register multiplicity from an explicit causal-register operator, action count, or graph rule rather than treating it as the preferred branch interpretation.

---

# Part III. Merged `alpha^2 = 6` Proof

## Target

The QCD branch uses:

`xi = hbar c / E`,

and:

`L_c = alpha xi`.

The Bridge patch load identity gives:

`N_L delta_B = alpha^2`.

So `alpha^2` is interpreted as the dimensionless collective Bridge/coherence load of the first fully formed stable patch.

The desired selector is:

`alpha^2 = 6`.

## Why the first stable baryonic patch is three-body

A one-body object has no internal relational closure.

A two-body object can form a line, but it cannot close a nontrivial color/phase-neutral three-slot cancellation pattern.

A three-body patch can support:

`1 + exp(2pi i / 3) + exp(4pi i / 3) = 0`.

Equivalently, it supports:

`sum_n exp(i phi_n) = 0`

with:

`phi = {0, 2pi/3, 4pi/3}`.

Thus the minimal baryonic coherence patch is the three-body phase-neutral patch.

## Directed retarded burden count

The minimal complete relational graph on three constituents is:

`K_3`.

It has:

`C(3, 2) = 3`

undirected pair relations.

But Causal Coherence does not permit an instantaneous symmetric relation as primitive.

For a stable retarded relation between `i` and `j`, the two update facts are distinct:

- `i` receives `j_past`,
- `j` receives `i_past`.

Therefore each undirected pair contributes two directed causal bookkeeping burdens.

For three constituents:

`N_burden = n(n - 1) = 3(2) = 6`.

So:

`alpha^2 = N_burden = 6`.

Therefore:

`alpha = sqrt(6)`.

## Why this is not double counting

The two arrows on a pair are not duplicate labels.

They differ by source event, receiving event, retarded time, local phase update, and correction direction.

Removing one arrow leaves a one-sided drive rather than mutual retarded coherence.

So stable pairwise coherence requires two directed burdens per pair.

## Neighboring-count pressure tests

`3` undercounts because it treats each pair as one instantaneous symmetric relation.

`5` undercounts because a complete directed three-node patch has six arrows; removing one breaks mutual closure.

`7` overcounts unless a seventh independent physical register is defined. If the seventh item is only "the whole baryon," it double-counts closure already generated by the six directed arrows.

`9` overcounts by including self-pairs. Local self-registers are phase states, not separated retarded inter-constituent burdens.

The minimal directed separated-burden count is exactly:

`6`.

## Conditional theorem

If:

1. the first stable baryonic coherence patch is the minimal three-body color/phase-neutral patch,
2. stable coherence requires directed retarded update between every distinct pair of constituents,
3. each directed retarded update contributes one Bridge/coherence burden to the full-patch load,

then:

`alpha^2 = 6`.

## Remaining hard point

The strongest remaining attack surface is the exact identification:

`alpha^2 = N_burden`.

The next formal proof target is to show that each directed retarded edge contributes exactly one Bridge/coherence burden in the `alpha^2` load count.

---

# Part IV. Combined Closure

With:

`alpha = sqrt(6)`,

and:

`beta = 4pi`,

the horizon branch:

`R_Lambda = beta alpha^3 xi^3 / l_P^2`

becomes:

`R_Lambda = 24 pi sqrt(6) xi^3 / l_P^2`.

Using:

`xi = hbar c / E`

and:

`l_P^2 = hbar G / c^3`,

this gives:

`R_Lambda = 24 pi sqrt(6) hbar^2 c^6 / (G E^3)`.

Therefore:

`H_Lambda = c / R_Lambda`

becomes:

`H_Lambda = G E^3 / (24 pi sqrt(6) hbar^2 c^5)`.

The structural selector result is:

`beta alpha^3 = 24 pi sqrt(6)`.

---

# Part V. Current Verdict

The two independent lineages agree on the central structure:

- `beta = 4pi` follows from directed-return horizon dilution,
- `alpha^2 = 6` follows from minimal three-body directed retarded burden count.

The merged proof is stronger than either source alone.

The proof is still conditional, not final from `P0` alone.

The two main remaining formal targets are:

1. derive `b = 2pi` from a causal-register operator/action count,
2. derive the exact equality between directed retarded edge burden and the `alpha^2` Bridge load count.

Until those are finished, the honest label is:

`convergent conditional proof package`.
