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

It should be first order in time and analytic near the fixed point.

---

## Part III. The Minimal Causal Horizon ODE

The simplest first-order law satisfying all four conditions is:

`dR/dt = c (1 - R/R_Lambda)`

Why this law?

### 1. It respects the causal bound
Since `0 <= R <= R_Lambda` during the relaxation phase,

`0 <= dR/dt <= c`

### 2. It gives the correct origin behavior
For `R << R_Lambda`,

`dR/dt ~= c`

so

`R(t) ~= c t`

at early times.

### 3. It has the required vacuum fixed point
At

`R = R_Lambda`

we get

`dR/dt = 0`

So `R_Lambda` is a stable asymptotic causal horizon.

### 4. It is the minimal linear relaxation form
If the growth rate must vanish at the fixed point and equal `c` at zero radius, the lowest-order admissible interpolation is linear in the available causal slack:

`causal slack = 1 - R/R_Lambda`

So the horizon growth rate is:

`max causal rate * remaining causal slack`

This is exactly:

`dR/dt = c (1 - R/R_Lambda)`

### Interpretation
The horizon grows at the maximal causal rate when far from vacuum saturation. As the horizon approaches the asymptotic vacuum scale, the remaining room for genuinely new independent causal buffer shrinks linearly to zero.

That is the first-principles physical meaning of the equation.

---

## Part IV. Source-Sink Form Of The Same Law

The horizon energy law is

`E(R) = c^4 R / 2G`

Differentiate:

`dE/dt = (c^4 / 2G) dR/dt`

Insert the minimal horizon ODE:

`dE/dt = (c^4 / 2G) c (1 - R/R_Lambda)`

`dE/dt = c^5 / 2G - (c^5 / 2G) (R/R_Lambda)`

So the horizon evolution can be written as:

`dE/dt = S_0 - L(R)`

with

`S_0 = c^5 / 2G`

and

`L(R) = (c^5 / 2G) (R/R_Lambda)`

### Meaning of the terms

#### Source
`S_0 = c^5 / 2G`

is the maximal causal-horizon encoding power.

It is what you get if new causal buffer is opening at the maximum admissible rate `c`.

#### Sink
`L(R) = (c^5 / 2G) (R/R_Lambda)`

is the fraction of that budget consumed by maintaining the already-established vacuum horizon structure as the system approaches saturation.

At the fixed point:

`R = R_Lambda`

so

`S_0 = L(R_Lambda)`

and therefore

`dE/dt = 0`

This is exactly the vacuum/de Sitter balance condition.

---

## Part V. Explicit Solution

Solve

`dR/dt = c (1 - R/R_Lambda)`

Separate variables:

`dR / (1 - R/R_Lambda) = c dt`

or

`R_Lambda dR / (R_Lambda - R) = c dt`

Integrate:

`- R_Lambda ln(R_Lambda - R) = c t + constant`

Choose `R(0) = 0`. Then

`constant = - R_Lambda ln R_Lambda`

So:

`ln[(R_Lambda - R)/R_Lambda] = - c t / R_Lambda`

Therefore:

`R(t) = R_Lambda [1 - exp(-c t / R_Lambda)]`

Define

`t_Lambda = R_Lambda / c`

Then:

`R(t) = R_Lambda [1 - exp(-t/t_Lambda)]`

---

## Part VI. Early-Time Limit

For `t << t_Lambda`:

`exp(-t/t_Lambda) ~= 1 - t/t_Lambda`

So:

`R(t) ~= R_Lambda [1 - (1 - t/t_Lambda)]`

`R(t) ~= R_Lambda (t/t_Lambda)`

Since `t_Lambda = R_Lambda/c`, this becomes

`R(t) ~= c t`

So the theory automatically reproduces the causal age horizon at early times.

This is important:

the age-horizon/coasting branch is not separately inserted.
It is the small-`t` limit of the same equation.

---

## Part VII. Late-Time Limit

For `t >> t_Lambda`:

`exp(-t/t_Lambda) -> 0`

so

`R(t) -> R_Lambda`

Therefore the horizon approaches a constant asymptotic radius.

This is the vacuum fixed-point branch the theory needed.

No extra de Sitter radius was inserted as a geometry-first assumption.

It appears as the stable saturation scale of the causal-horizon relaxation law.

---

## Part VIII. Density Evolution

Insert the solution into the density law:

`rho(R) = 3 c^4 / (8 pi G R^2)`

with

`R(t) = R_Lambda [1 - exp(-t/t_Lambda)]`

Then:

`rho(t) = 3 c^4 / {8 pi G R_Lambda^2 [1 - exp(-t/t_Lambda)]^2}`

### Early time
For `t << t_Lambda`,

`R(t) ~= ct`

so

`rho(t) ~= 3 c^4 / [8 pi G (c^2 t^2)]`

`rho(t) ~= 3 c^2 / (8 pi G t^2)`

This is exactly the coasting causal-age result.

### Late time
For `t >> t_Lambda`,

`R(t) -> R_Lambda`

so

`rho(t) -> rho_Lambda = 3 c^4 / (8 pi G R_Lambda^2)`

So the same law flows from:

- an early `t^-2` total horizon background,
- to a late constant vacuum density.

That is a strong result.

---

## Part IX. Recovering `H(t)` As A Consequence

If the horizon radius is identified kinematically as

`R = c/H`

then the solution implies

`H(t) = c / R(t)`

`H(t) = c / {R_Lambda [1 - exp(-t/t_Lambda)]}`

Define

`H_Lambda = c / R_Lambda`

Then:

`H(t) = H_Lambda / [1 - exp(-H_Lambda t)]`

### Early time
For `H_Lambda t << 1`,

`1 - exp(-H_Lambda t) ~= H_Lambda t`

so

`H(t) ~= 1/t`

### Late time
For `H_Lambda t >> 1`,

`H(t) -> H_Lambda`

So the theory naturally yields:

- early coasting-like `H ~ 1/t`,
- late vacuum `H = constant`.

This is exactly the qualitative bridge that was missing.

---

## Part X. Effective Equation Of State

There is a very clean result here.

Take

`rho(R) = A/R^2`

with

`A = 3 c^4 / (8 pi G)`

Differentiate:

`dot(rho) = -2 A dot(R) / R^3`

Since `rho = A/R^2`, this is

`dot(rho) = -2 rho dot(R)/R`

Now if

`H = c/R`

then

`dot(rho) = -2 rho H dot(R)/c`

Use the continuity equation

`dot(rho) + 3 H (rho + p) = 0`

Substitute:

`-2 rho H dot(R)/c + 3H(rho + p) = 0`

Divide by `H rho`:

`-2 dot(R)/c + 3(1 + w) = 0`

where

`w = p/rho`

So:

`w = -1 + (2/3) dot(R)/c`

This is a major result.

It means the effective equation of state is determined directly by how fast the causal horizon is still growing.

### Apply the ODE
Using

`dot(R) = c(1 - R/R_Lambda)`

gives

`w(R) = -1 + (2/3)(1 - R/R_Lambda)`

So:

`w(R) = -1/3 - (2/3)(R/R_Lambda)`

Since

`R(t) = R_Lambda [1 - exp(-t/t_Lambda)]`

this becomes

`w(t) = -1 + (2/3) exp(-t/t_Lambda)`

### Limits

#### Early time
`t << t_Lambda`

`exp(-t/t_Lambda) ~= 1`

so

`w -> -1/3`

#### Late time
`t >> t_Lambda`

`exp(-t/t_Lambda) -> 0`

so

`w -> -1`

This is exactly the flow one would want:

- early total causal-horizon background: coasting border `w = -1/3`
- late vacuum fixed point: true de Sitter `w = -1`

That is the strongest result in this note.

---

## Part XI. What This Solves

This new equation solves several real problems at once.

### 1. It removes the need to start by plugging in `H`
The theory can begin with `R(t)` directly and derive `H(t)` later.

### 2. It unifies the age horizon and vacuum horizon
The age-horizon branch and de Sitter branch become early and late limits of one law.

### 3. It explains why the total horizon budget first behaves like `w = -1/3`
That follows from maximal causal growth `dot(R) = c`.

### 4. It explains how a true `w = -1` vacuum branch can emerge
That follows from horizon saturation `dot(R) -> 0`.

### 5. It identifies the missing vacuum scale cleanly
The only remaining undetermined quantity is `R_Lambda`, or equivalently `H_Lambda`.

This is much better than leaving the whole expansion history undetermined.

---

## Part XII. What It Still Does Not Solve

This note still does **not** derive the numerical value of `R_Lambda` from `P0` alone.

It derives the **form** of the horizon evolution law once a vacuum fixed-point radius exists.

So the remaining unsolved question is now precise:

What fixes `R_Lambda`?

That question is much narrower than the original open problem.

Now the theory no longer needs:

- an entire arbitrary `H(t)` inserted from observation.

It only still needs:

- one vacuum saturation scale.

That is a huge reduction in freedom.

---

## Part XIII. Where `R_Lambda` Might Come From Next

The next closure target is to derive `R_Lambda` from one additional first-principles condition.

The most likely options are:

### Option 1. Entropy balance
Set the asymptotic horizon by maximizing causal entropy subject to finite update.

### Option 2. Condensation balance
Set `R_Lambda` where the source from nothing-decay equals the irreversible sink into stable coherent structures.

### Option 3. Causal-tension threshold
Set `R_Lambda` where the residual uncondensed vacuum update load reaches a fixed fraction of maximum causal tension.

### Option 4. Bridge-cell persistence
Set `R_Lambda` by requiring that one new independent horizon update per cycle costs exactly the remaining irreducible vacuum update power.

This note does not decide between them yet.

But it narrows the problem enough that the next step is no longer vague.

---

## Part XIV. Strongest Honest Claim

The strongest honest claim after this derivation is:

Causal Coherence can derive a minimal first-principles horizon evolution law,

`dR/dt = c (1 - R/R_Lambda)`

which yields:

- `R(t) ~= ct` at early times,
- `R(t) -> R_Lambda` at late times,
- `rho(t) ~= 3 c^2 / (8 pi G t^2)` at early times,
- `rho(t) -> 3 c^4 / (8 pi G R_Lambda^2)` at late times,
- `H(t) ~= 1/t` at early times,
- `H(t) -> c/R_Lambda` at late times,
- `w(t) -> -1/3` early,
- `w(t) -> -1` late.

The remaining task is to derive `R_Lambda` itself from one more causal closure condition.

That is serious progress.

---

## Final Verdict

Does this fully solve the cosmology problem?

No.

Does it solve the exact gap that was making the horizon derivation look incomplete?

Largely, yes.

It replaces:

"We have the density law but not the evolution."

with:

"We have a first-principles candidate evolution law that naturally interpolates between the causal-age branch and the vacuum fixed-point branch, and only one vacuum saturation scale remains to be derived."

That is a real tightening of the theory.
