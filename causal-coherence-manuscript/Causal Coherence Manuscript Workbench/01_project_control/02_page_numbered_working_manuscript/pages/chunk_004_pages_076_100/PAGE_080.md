# Page 080

Chunk: `chunk_004_pages_076_100`

- `3` retarded transport channels,
- and `3` phase burdens,

where the phase burdens can be counted equivalently as either

- `3` local phase registers,

or

- `2` independent relative phases plus `1` neutrality-closure condition.

Both routes give

`N_burden = 6`.

That makes

`alpha^2 = 6`

the strongest exact selector in the theory so far.

# Source: QCD Alpha Delay Loop Closure

Source path: `01_project_control/02_page_numbered_working_manuscript/03_current_synthesis_and_navigation/04_rebuilt_master_derivative_work/05_strict_derivation_derivative_work/06_proofs_rebuttals_and_status_maps/07_qcd_cosmology_closure_derivative_work/qcd_horizon_closure_files/CAUSAL_QCD_ALPHA_DELAY_LOOP_CLOSURE.md`

# QCD `alpha` Closure: Delay-Loop Phase-Lag Attack

## Purpose
This file attacks the remaining QCD coherence factor

`r_* = alpha xi`

from the internal timing logic of Causal Coherence.

The question is:

"Can `alpha` be derived from retarded phase-lock failure instead of left as an empirical factor?"

The answer from this note is:

yes, conditionally.

The strongest closure found here is

`alpha = pi gamma_eff / 2`

where `gamma_eff` is the Lorentz dilation factor of the **coherence-carrying update channel** at the breakup threshold.

This is not yet a final theorem, because `gamma_eff` still needs a fully internal derivation from the flux-tube dynamics.

But it does something important:

it turns `alpha` from a loose fitting factor into a delayed-feedback instability threshold.

---

## Part I. What Needs To Be Explained

The theory already states:

- `xi = hbar c / m_eff`
- `r_* = alpha xi`
- empirically `alpha ~ 2 - 3`

The problem is that the old `alpha ~ 2-3` was a good phenomenological band, but not a clean internal derivation.

So the goal here is to derive that band from:

- retarded interaction only,
- finite light-cone delay,
- phase-lock stability,
- and the same round-trip ontology used elsewhere in the theory.

---

## Part II. First Hard Lower Bound: `alpha >= 2`

Before doing the dynamical derivation, there is already a structural lower bound.

When the original flux tube breaks, the theory says the vacuum nucleates a new `q qbar` pair so that one overstretched relation becomes two shorter causally valid ones.

For that to work, the parent separation must at least be long enough to split into two daughter coherent segments of order `xi`.

So the parent length must satisfy

`r_* >= 2 xi`

which means

`alpha >= 2`.

This is not the whole derivation, but it matters:

it explains why `alpha` should not be near `1`.

The breakup event has to create room for **two** valid post-reset coherence segments, not one.

---

## Part III. Delayed Feedback Loop Formulation

Now treat the flux tube as what the theory already says it is:

a retarded phase-lock loop.

### 1. IR carrier frequency
From

`xi = hbar c / m_eff`

the proper-frame coherence carrier frequency is

`omega_0 = m_eff / hbar = c / xi`

where `m_eff` is being used in energy units, consistent with the rest of the theory.

### 2. Dilated update rate
If the coherence carrier is moving relativistically, the lab-frame update frequency is slowed:

`omega_eff = omega_0 / gamma_eff = c / (gamma_eff xi)`

This uses the same dilation logic already present elsewhere in the theory.
