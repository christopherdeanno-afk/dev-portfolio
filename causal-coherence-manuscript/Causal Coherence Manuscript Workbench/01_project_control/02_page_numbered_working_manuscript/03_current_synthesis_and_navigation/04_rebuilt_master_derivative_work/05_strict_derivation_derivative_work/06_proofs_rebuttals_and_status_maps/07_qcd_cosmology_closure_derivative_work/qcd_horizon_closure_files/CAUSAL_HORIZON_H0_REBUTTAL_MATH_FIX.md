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

## Part IV. Recovering `H` As A Consequence, Not An Input

Now suppose the horizon that controls the total causal energy budget is self-consistently identified with the Hubble-scale causal radius:

`R = c/H`

and also with the causal age horizon in the self-similar phase:

`R = c t`

Then:

`c/H = c t`

so

`H = 1/t`

This is a coasting-law result.

Substitute `H = 1/t` into

`rho(t) = 3 c^2 / (8 pi G t^2)`

and you recover

`rho = 3 c^2 H^2 / (8 pi G)`

Now the Friedmann critical-density form is not being used to define the density.

It is being recovered from the self-consistency condition

`R = c t = c/H`

This is a stronger rebuttal than the original one.

---

## Part V. Effective Equation Of State Of The Total Horizon Budget

There is another useful result hiding in the current math.

Take

`E(R) = c^4 R / 2G`

and

`V(R) = 4 pi R^3 / 3`

Define the effective thermodynamic pressure by

`p_eff = - dE/dV`

Compute:

`dE/dR = c^4 / 2G`

`dV/dR = 4 pi R^2`

So:

`p_eff = - (dE/dR) / (dV/dR)`

`p_eff = - [c^4 / 2G] / [4 pi R^2]`

`p_eff = - c^4 / (8 pi G R^2)`

But

`rho(R) = 3 c^4 / (8 pi G R^2)`

Therefore:

`p_eff = - rho / 3`

So the total causal-horizon energy budget behaves like an effective fluid with

`w_eff = p/rho = -1/3`

This matters because it explains something important:

The current derivation naturally describes the **total causal-horizon background**, not dark energy specifically.

A `w = -1/3` total fluid is the borderline coasting case, exactly what you expect from a self-similar horizon that expands causally.

That is mathematically consistent with:

- `rho proportional to t^-2`,
- `H = 1/t`,
- `a(t) proportional to t`.

So the total horizon law has a built-in dynamical meaning.

---

## Part VI. Why This Helps The Rebuttal

The original rebuttal said:

"Correct: we do not derive `H_0`. Incorrect: that makes the derivation empty."

This is true, but the math can make the rebuttal sharper.

The sharper version is:

1. The theory first derives

   `E(R) = c^4 R / 2G`

   and

   `rho(R) = 3 c^4 / (8 pi G R^2)`

2. If the relevant horizon is taken to be the causal age horizon, then

   `R_c(t) = c t`

   and the theory directly gives

   `rho(t) = 3 c^2 / (8 pi G t^2)`

3. In the self-similar causal-horizon phase, identifying that horizon with `c/H` yields

   `H = 1/t`

4. Therefore the critical-density form

   `rho = 3 c^2 H^2 / (8 pi G)`

   is recovered as a consequence, not used as an input.

This is better than merely saying "we did not plug in Friedmann."

It says:

The theory can be written first in terms of causal time alone, and only later translated into the Hubble form.

---

## Part VII. What This Still Does Not Fix

This math does **not** yet derive the present observed `H_0` numerically from first principles.

Why not?

Because `H_0` is still tied to the present cosmic age:

`H_0 = 1/t_0`

and the current framework does not yet derive `t_0` from first principles.

So the improvement is real, but limited:

- it removes `H` from the front end of the derivation,
- but it does not remove the need for a present cosmic state variable.

That means the objection changes form:

The theory is no longer "plugging in `H_0` to get the density."

It is instead:

"The theory still needs the present causal age, or an equivalent cosmological evolution law, to get the present numerical density."

That is a better and more precise objection.

---

## Part VIII. Dark Energy Specifically Still Needs A Second Equation

The total causal-horizon law gives:

`w_total = -1/3`

That is not the same as a pure vacuum component with

`w_Lambda = -1`

So the current math naturally supports the statement:

The derivation gives the total causal-horizon energy budget, not the dark-energy partition by itself.

For dark energy specifically, the theory still needs a second dynamical equation that selects a vacuum horizon `R_Lambda`.

In mathematical form, the missing step likely has to look like a horizon evolution law:

`(c^4 / 2G) dR/dt = S_nothing(R, ...) - L_condensation(R, ...)`

where:

- `S_nothing` is the source from ongoing nothing-decay / new causal-buffer encoding,
- `L_condensation` is the sink into phase-locked matter, radiation, black holes, or other channels.

Then two important regimes appear:

### 1. Self-similar causal horizon phase
If

`dR/dt = c`

then

`R = c t`

and the theory gives the coasting total background:

- `rho proportional to t^-2`
- `w_total = -1/3`
- `H = 1/t`

### 2. Vacuum fixed-point phase
If a true vacuum horizon exists, it must satisfy

`dR_Lambda/dt = 0`

which means

`S_nothing(R_Lambda, ...) = L_condensation(R_Lambda, ...)`

At that fixed point,

`R_Lambda = constant`

and therefore

`rho_Lambda = 3 c^4 / (8 pi G R_Lambda^2) = constant`

That is the form needed for a genuine de Sitter-like vacuum component.

So the missing mathematical object is now clearer:

not a revised density formula,
but a source-sink evolution equation for the causal horizon itself.

---

## Part IX. Stronger Rebuttal Text

Here is the stronger version the math seems to support:

The theory does not yet derive the present numerical value of `H_0` from first principles. But the horizon-density derivation is still not circular.

The derivation first gives the causal-horizon law

`rho(R) = 3 c^4 / (8 pi G R^2)`

independently of Friedmann dynamics.

If the relevant horizon is taken first as the causal age horizon,

`R_c(t) = c t`

then the theory gives directly

`rho(t) = 3 c^2 / (8 pi G t^2)`

without inserting `H`.

Only after that, in the self-similar phase where the causal horizon coincides with the Hubble-scale radius, does the theory recover

`H = 1/t`

and therefore

`rho = 3 c^2 H^2 / (8 pi G)`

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
