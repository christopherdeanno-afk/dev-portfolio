# Page 100

Chunk: `chunk_004_pages_076_100`

So the sharpened closure law is:

`R_Lambda = 4pi L_c^3 / l_P^2`

or, conservatively,

`R_Lambda = 2pi L_c^3 / l_P^2`.

If the round-trip logic is taken seriously all the way through, the preferred statement is:

"The late vacuum horizon is the image of the first fully formed coherent patch under the Bridge-area map, with coefficient `4pi`."

# Source: Horizon Evolution First Principle

Source path: `01_project_control/02_page_numbered_working_manuscript/03_current_synthesis_and_navigation/04_rebuilt_master_derivative_work/05_strict_derivation_derivative_work/06_proofs_rebuttals_and_status_maps/07_qcd_cosmology_closure_derivative_work/qcd_horizon_closure_files/CAUSAL_HORIZON_EVOLUTION_FROM_FIRST_PRINCIPLE.md`

# Causal Horizon Evolution From First Principle

## Purpose
This file attempts the missing cosmological step directly:

derive a horizon-evolution law from the first principle of Causal Coherence,
rather than plugging in `H(t)` or a de Sitter radius by hand.

The goal is not to pretend the problem is fully solved if it is not.

The goal is to see how far the theory can go from:

- real Lorentzian causality,
- invariant update limit `c`,
- would-be nothing requiring physical encoding,
- the horizon energy law

`E(R) = c^4 R / 2G`

and the associated density law

`rho(R) = 3 c^4 / (8 pi G R^2)`.

The key result of this note is that a **minimal first-principles horizon ODE** can be built:

`dR/dt = c (1 - R/R_Lambda)`

This is not yet the final theorem of the theory.

But it does three important things:

1. reproduces the early causal-age regime `R ~ ct`,
2. yields a late de Sitter-like fixed point `R -> R_Lambda`,
3. gives a continuous effective equation-of-state flow from `w = -1/3` to `w = -1`.

That is a real mathematical step forward.

---

## Part I. First Principle Restated

The first principle is:

Only Lorentzian causal process is physically admissible.

So:

- the light cone is fundamental,
- `c` is the invariant update limit,
- no region of reality can become causally accessible faster than `c`,
- any newly opened causal relation must become physically encoded,
- stable structure is phase-locked coherence under finite delay.

From this, the theory already has:

- total horizon energy:

`E(R) = c^4 R / 2G`

- total horizon density:

`rho(R) = 3 c^4 / (8 pi G R^2)`

The missing piece is:

What determines `R(t)`?

---

## Part II. What The Evolution Law Must Satisfy

Any candidate horizon law built from the first principle must satisfy four causal conditions.

### Condition 1. Causal speed bound
The horizon cannot grow faster than the invariant update speed:

`dR/dt <= c`

### Condition 2. Origin limit
Near the origin, when no large-scale saturation has yet occurred, the horizon should reduce to the causal age horizon:

`R(t) ~ c t`

So initially:

`dR/dt -> c`

### Condition 3. Vacuum fixed point
If there is a true vacuum/de Sitter branch, the horizon must approach a constant asymptotic radius `R_Lambda`:

`R(t) -> R_Lambda`

and therefore

`dR/dt -> 0`

### Condition 4. Minimal closure
If no additional structure is assumed, the law should depend only on:

- the causal speed `c`,
- the current horizon radius `R`,
- the asymptotic causal radius `R_Lambda`.
