# Baryonic `alpha^2 = 6`: v2.1 Directed-Burden Proof Attempt

## Status

This is a proof-attempt paper.

It does **not** claim that `alpha^2 = 6` has been proven from `P0` alone.

It attempts to harden the six-burden branch by replacing a loose bookkeeping count with a minimal directed-retarded coherence graph.

The target is:

`alpha^2 = 6`.

The desired interpretation is:

`alpha^2` counts the number of independent causal bookkeeping burdens carried by the first fully formed stable baryonic coherence patch.

---

## Part I. Existing Branch Structure

The QCD branch uses:

`xi = hbar c / E`,

where `xi` is the bare coherence length.

The first fully formed coherence patch is:

`L_c = alpha xi`.

The Bridge patch load scales as:

`N_L delta_B = alpha^2`.

So `alpha^2` is not merely a square inserted for convenience.

It is the dimensionless collective Bridge/coherence load of the full patch relative to the bare coherence length.

Therefore, if the first stable baryonic patch carries exactly six independent causal bookkeeping burdens, then:

`alpha^2 = 6`.

---

## Part II. Why The First Stable Patch Is Three-Body

A one-body object has no internal relational closure.

A two-body object can form a line, but it cannot close a nontrivial color-neutral three-phase cancellation pattern.

The minimal baryonic coherence patch is three-body because it can support the phase-slot cancellation:

`1 + exp(2pi i / 3) + exp(4pi i / 3) = 0`.

Equivalently:

`sum_n exp(i phi_n) = 0`

with:

`phi = {0, 2pi/3, 4pi/3}`.

So the first stable baryonic patch is the minimal closed three-phase object.

---

## Part III. The Undirected Skeleton: `K_3`

A three-body coherent patch has three constituents.

The minimal complete relational graph on three constituents is the triangle graph:

`K_3`.

It has:

`E(K_3) = 3`

undirected pair relations.

These are the three pairwise coherence channels:

`12`, `23`, `31`.

If interaction were instantaneous and symmetric, one might stop at `3`.

But Causal Coherence does not allow instantaneous symmetric relation as primitive.

All separated relation is retarded.

---

## Part IV. Retarded Relation Makes The Graph Directed

For a stable retarded system, relation `i-j` is not one bookkeeping burden.

It is two directed update requirements:

- `i` must update from the past-light-cone state of `j`,
- `j` must update from the past-light-cone state of `i`.

These are not the same causal operation because they live on opposite retarded response maps.

Therefore each undirected edge of `K_3` becomes two directed causal burdens.

The directed complete graph on three nodes has:

`3 x 2 = 6`

ordered edge burdens.

Equivalently:

`N_directed = n(n - 1)`

with:

`n = 3`,

so:

`N_directed = 3(2) = 6`.

---

## Part V. Why This Is Not Double Counting

The two directions of an edge are not duplicate labels.

They correspond to different retarded update facts:

`i receives j_past`,

and:

`j receives i_past`.

A stable coherent patch must satisfy both.

If only one direction is counted, the object is a one-way signal relation, not mutual causal coherence.

So the directed count is required by the ontology itself.

This is the key v2.1 hardening step.

---

## Part VI. Why The Count Is Not `3`

`3` counts undirected pair channels.

That count silently treats the pair relation as if both sides share one instantaneous symmetric present.

But the first principle forbids a true global present.

Therefore `3` is an undercount.

It forgets that each constituent receives a delayed state and must also present a delayed state to its partner.

So:

`N_burden != 3`.

---

## Part VII. Why The Count Is Not `9`

`9` would count all ordered pairs including self-pairs:

`n^2 = 9`.

But self-pairs are not separated retarded coherence burdens.

A self-register may carry local phase state, but it is not an inter-constituent causal update channel.

For separated retarded relation, the correct ordered-pair count excludes self-pairs:

`n(n - 1)`.

For `n = 3`:

`n(n - 1) = 6`.

So `9` is an overcount.

---

## Part VIII. Relation To The Earlier Register/Reduced Counts

The earlier six-burden proof gave two equivalent descriptions:

1. register view:
   `3` transport channels + `3` local phase registers = `6`,

2. reduced view:
   `3` transport channels + `2` independent relative phases + `1` neutrality closure = `6`.

The directed-burden view gives a third route:

3. directed retarded graph view:
   `3` undirected pair channels x `2` retarded directions = `6`.

These are not three unrelated numerology tricks.

They are three representations of the same fact:

A minimal stable baryonic patch has three nodes and must maintain mutual retarded coherence among all distinct node pairs.

---

## Part IX. Conditional Theorem

### Theorem

If the first stable baryonic coherence patch is the minimal three-body color/phase-neutral patch,
and if stable coherence requires directed retarded update between every distinct pair of constituents,
then the patch carries exactly six independent causal bookkeeping burdens.

Therefore:

`alpha^2 = 6`.

### Proof

The minimal three-body patch has:

`n = 3`

constituents.

Stable pairwise coherence requires a complete relational graph:

`K_3`.

The undirected graph `K_3` has:

`3`

edges.

Retarded causal update is directed, so each undirected edge contributes two ordered update burdens.

Therefore:

`N_burden = 2 x 3 = 6`.

Equivalently:

`N_burden = n(n - 1) = 3(2) = 6`.

Since the branch identifies the full patch collective load with:

`alpha^2 = N_burden`,

we get:

`alpha^2 = 6`.

QED, conditional on the directed-retarded graph model of the first stable baryonic coherence patch.

---

## Part X. Consequences

If:

`alpha^2 = 6`,

then:

`alpha = sqrt(6)`.

The delay-loop relation gives:

`alpha = pi gamma_eff / 2`.

Therefore:

`gamma_eff = 2 sqrt(6) / pi`.

With the preferred horizon branch:

`beta = 4pi`,

we obtain:

`R_Lambda = beta alpha^3 xi^3 / l_P^2`.

So:

`R_Lambda = 24 pi sqrt(6) xi^3 / l_P^2`.

And:

`H_Lambda = c / R_Lambda`.

---

## Part XI. Remaining Attack Surface

The proof attempt still has one clear vulnerability:

it must be shown that the directed-retarded graph burdens are exactly the same objects as the Bridge/coherence burdens counted by `alpha^2`.

That is a sharper target than before.

The old soft question was:

"Why six?"

The v2.1 question becomes:

"Can each directed retarded edge of the minimal baryonic coherence graph be represented as one unit of Bridge/coherence burden?"

That is the next formal target.

---

## Final Verdict

The v2.1 proof attempt improves the six-burden branch by deriving `6` from the minimal directed graph of a three-body retarded coherent patch.

The count is:

`N_burden = n(n - 1) = 3(2) = 6`.

This gives:

`alpha^2 = 6`.

The result is not yet a theorem from `P0` alone, but it is stronger than a numerical fit because it follows from:

- minimal three-phase baryonic closure,
- complete pairwise coherence among three constituents,
- retarded update directionality,
- and exclusion of non-retarded self-pairs.
