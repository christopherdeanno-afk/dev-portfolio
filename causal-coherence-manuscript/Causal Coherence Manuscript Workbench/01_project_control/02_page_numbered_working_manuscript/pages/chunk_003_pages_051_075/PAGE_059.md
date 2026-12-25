# Page 059

Chunk: `chunk_003_pages_051_075`

`E = N epsilon = c^4 R / (2G)`

Divide by

`V = 4 pi R^3 / 3`

to obtain

`rho = 3 c^4 / (8 pi G R^2)`

and for `R = c/H`:

`rho = 3 c^2 H^2 / (8 pi G)`

### Hidden assumptions check
- Area-count law is not yet derived from `P0` alone.
- Real cycle time `2 pi R / c` is a strong geometric-phase assumption.

### Status
The algebra is closed once these inputs are granted.

---

## What This File Proves So Far

The challenge is now stated correctly.

What already follows strongly from the first principle:

- Lorentzian local structure
- delay as primitive operational relation
- retarded admissible interaction
- coherence as bounded phase error
- collapse as synchronization failure
- matter as stable asynchronous coherence

What can be pushed further with a small number of named extra inputs:

- Schrodinger envelope dynamics
- gauge-covariant coupling
- magnetic spin coupling
- universal gravitational bookkeeping
- Bridge Constant crossing
- horizon energy density law

What still needs the hardest version of the proof:

- full spinor algebra from causality alone
- full gravitational tensor law from causality alone
- area law from causality alone
- exact horizon cycle factor from causality alone

---

## The Real Standard

The real standard is not:

"Can the theory be made to sound causal?"

The real standard is:

"How much of known physics can be forced out of the invariant light cone before any packaged equation is imported?"

That is the actual challenge now.

# Source: Strict Steps 1 To 13

Source path: `01_project_control/02_page_numbered_working_manuscript/03_current_synthesis_and_navigation/04_rebuilt_master_derivative_work/05_strict_derivation_derivative_work/strict_derivation_files/CAUSAL_COHERENCE_STRICT_STEPS_1_TO_13.md`

# Causal Coherence: Strict Steps 1-13

## Purpose
This file expands Steps `1` through `13` of `CAUSAL_COHERENCE_STRICT_DERIVATION_LEDGER.md` into a more explicit mathematical track.

This is still a no-shortcut document:

- no Euclidean ontology,
- no textbook equation used just because it is famous,
- every equation must be justified by prior causal structure or named as an extra input.

The starting primitive remains:

`P0`: there exists an invariant null causal structure, and physically admissible influence cannot propagate outside it.

---

## Setup

Let spacetime events be labeled locally by coordinates

`X = (ct, x, y, z)^T`

and let the local null cone be the set of all `X` satisfying

`x^2 + y^2 + z^2 = c^2 t^2`

or equivalently

`Q(X) = X^T eta X = 0`

for some quadratic form `eta` to be determined.

The admissibility assumptions used in this file are:

- local homogeneity,
- local isotropy,
- relativity of inertial frames,
- retarded physical response,
- linear small-signal limit.

---

## Step 1. Local Lorentzian Structure

### Claim
The invariant causal cone forces local Lorentzian structure.

### Derivation
Take two inertial coordinate systems related locally by a linear map

`X' = Lambda X`

Local linearity follows from homogeneity: if the local vacuum law is the same at every nearby point, then infinitesimal inertial coordinate changes cannot depend on position to first order.

The null cone is physically invariant, so:
