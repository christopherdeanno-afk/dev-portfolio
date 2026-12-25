# Page 110

Chunk: `chunk_005_pages_101_125`

So `H` can be recovered as a consequence of the causal-horizon dynamics rather than used as the starting input.

What remains open is not the density law itself, but the full cosmological evolution problem: deriving the present causal age, the vacuum fixed-point horizon `R_Lambda`, and the partition of the total causal-horizon energy budget into dark energy, dark matter, ordinary matter, radiation, and black holes.

That is future work, not proof that the current derivation is empty.

---

## Part X. Final Verdict

Can the math fix the objection completely?

No. Not yet.

Can the math improve the objection substantially?

Yes.

It can do three real things:

1. remove explicit `H` from the front end of the derivation,
2. derive a self-similar causal-horizon phase with
   - `R = c t`
   - `rho = 3 c^2 / (8 pi G t^2)`
   - `H = 1/t`
   - `w_total = -1/3`,
3. identify exactly what additional equation is needed to derive `R_Lambda` and the present energy partition.

So the best honest statement is:

The current math does not yet predict `H_0` or `R_Lambda` numerically from first principles, but it can derive the total causal-horizon density law in a way that no longer needs to start by plugging in `H`. The remaining missing piece is a genuine horizon-evolution equation for nothing-decay versus condensation.

# Source: Horizon R Lambda Entropy Tension

Source path: `01_project_control/02_page_numbered_working_manuscript/03_current_synthesis_and_navigation/04_rebuilt_master_derivative_work/05_strict_derivation_derivative_work/06_proofs_rebuttals_and_status_maps/07_qcd_cosmology_closure_derivative_work/qcd_horizon_closure_files/CAUSAL_HORIZON_RLAMBDA_ENTROPY_TENSION_ATTACK.md`

# Causal Horizon `R_Lambda`: Entropy-Balance And Tension-Threshold Attack

## Purpose
This file attacks the remaining vacuum-horizon scale `R_Lambda` from two directions:

1. entropy balance,
2. causal-tension threshold.

The aim is not to fake a full derivation if one is not there.

The aim is to see whether both routes collapse to the same missing object.

They do.

The result is:

Both attacks reduce the determination of `R_Lambda` to a single irreducible vacuum scale:

- either a vacuum encoding temperature `T_*`,
- or an equivalent vacuum surface tension `sigma_*`.

The two are dual.

That means the open problem is now much smaller than "derive all of cosmology."

It becomes:

derive one vacuum scale from the first principle.

---

## Part I. Starting Point

From the previous causal-horizon derivation:

`E(R) = c^4 R / 2G`

`rho(R) = 3 c^4 / (8 pi G R^2)`

and from the Bridge Constant:

`B = hbar G / c^4`

`l_P^2 = cB = hbar G / c^3`

The horizon information count is:

`N = A / (4 l_P^2)`

with

`A = 4 pi R^2`

so

`N = pi R^2 / l_P^2`

The question is:

What fixes the asymptotic vacuum horizon `R_Lambda`?

---

## Part II. Attack 1: Entropy Balance

### 1. Horizon entropy
The horizon entropy carried by the causal screen is

`S(R) = k_B A / (4 l_P^2)`

For a sphere:

`S(R) = k_B pi R^2 / l_P^2`

Using

`l_P^2 = hbar G / c^3`

this becomes

`S(R) = k_B pi c^3 R^2 / (hbar G)`
