# Page 107

Chunk: `chunk_005_pages_101_125`

## Part VIII. Next Proof Target

The next hard step is now clear:

derive `beta` and `alpha` from exact causal phase geometry, not just from a plausible range.

If that can be done, the theory stops being:

"a framework that reproduces the right scaling"

and becomes:

"a framework that predicts the late vacuum scale from its own first principle."

# Source: Horizon H0 Rebuttal Math Fix

Source path: `01_project_control/02_page_numbered_working_manuscript/03_current_synthesis_and_navigation/04_rebuilt_master_derivative_work/05_strict_derivation_derivative_work/06_proofs_rebuttals_and_status_maps/07_qcd_cosmology_closure_derivative_work/qcd_horizon_closure_files/CAUSAL_HORIZON_H0_REBUTTAL_MATH_FIX.md`

# Causal Horizon vs `H_0`: Mathematical Fix Attempt

## Purpose
This note addresses the objection:

"Your horizon-density derivation only works after you plug in `R = c/H_0`. So it does not really derive anything fundamental."

The goal is to see whether the existing causal-horizon math can do better than that.

Short answer:

Yes, partially.

The current framework can be sharpened so that the first derivation is written in terms of **causal time** rather than observed `H_0`.

It still does **not** derive the present numerical value of `H_0` or the vacuum/de Sitter horizon `R_Lambda` from first principles.

But it does go further than the original rebuttal by deriving a self-similar causal-horizon evolution law.

---

## Part I. Start Without `H`

The original derived law is

`E(R) = c^4 R / 2G`

and therefore

`rho(R) = 3 c^4 / (8 pi G R^2)`

The objection appears when one writes

`R = c/H`

and then obtains

`rho = 3 c^2 H^2 / (8 pi G)`

because that can sound like:

"You inserted `H` from observation."

So do not begin there.

Begin with the causal horizon itself.

---

## Part II. If The Relevant Horizon Is The Causal Age Horizon

Define the causal age horizon as the maximum causal reach since origin:

`R_c(t) = c t`

This is not a Friedmann input. It is the direct causal statement that no causal influence can propagate farther than `c t` after elapsed cosmic time `t`.

Now substitute this directly into the horizon law:

`rho(t) = 3 c^4 / (8 pi G R_c(t)^2)`

with

`R_c(t) = c t`

Then:

`rho(t) = 3 c^4 / [8 pi G (c^2 t^2)]`

`rho(t) = 3 c^2 / (8 pi G t^2)`

This is already stronger than the original form for rebuttal purposes:

The density law can be written directly as a function of causal age, without ever inserting `H`.

---

## Part III. Total Horizon Energy Growth

Using

`R_c(t) = c t`

the total causal-horizon energy becomes

`E(t) = c^4 R_c(t) / 2G`

`E(t) = c^4 (c t) / 2G`

`E(t) = c^5 t / 2G`

Differentiate:

`dE/dt = c^5 / 2G`

So the framework predicts a constant causal-horizon update power:

`P_causal = c^5 / 2G`

This is a nontrivial result.

It means:

- the total causal-horizon energy grows linearly with cosmic time,
- while the volume grows as `t^3`,
- so the average density falls as `t^-2`.

That part is not observational plug-in. It is a direct consequence of:

- the horizon law `E proportional to R`,
- and the causal horizon law `R_c = c t`.

---
