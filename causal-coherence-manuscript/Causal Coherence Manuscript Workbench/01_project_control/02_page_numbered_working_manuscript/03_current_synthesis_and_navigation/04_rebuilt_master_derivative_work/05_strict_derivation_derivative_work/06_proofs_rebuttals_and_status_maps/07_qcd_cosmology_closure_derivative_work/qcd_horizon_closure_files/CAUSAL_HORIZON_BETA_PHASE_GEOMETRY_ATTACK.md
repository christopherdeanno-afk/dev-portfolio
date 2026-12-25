# Causal Horizon `beta`: Phase-Geometry Attack

## Purpose
This file attacks the remaining order-one coefficient

`R_Lambda = beta L_c^3 / l_P^2`

from the internal logic of Causal Coherence itself.

The main question is:

"Can the theory decide whether `beta` should be `pi`, `2pi`, or `4pi` without fitting cosmology by hand?"

The answer from this note is:

yes, to a useful degree.

The cleanest result is that the coefficient can be factorized into three distinct geometric/update pieces:

`beta = (a b) / d`

where

- `a` comes from the micro coherence-update path length,
- `b` comes from the effective Bridge-cell multiplicity of a fully formed coherent patch,
- `d` comes from the macro horizon temperature/update law.

Once those three pieces are separated, the theory strongly prefers:

`beta = 4pi`

with

`beta = 2pi`

as the conservative fallback if one refuses one of the round-trip multiplicity steps.

The old `beta = pi` branch survives only as the minimal one-sided leakage model, and is no longer the best internal candidate.

---

## Part I. General Coefficient Decomposition

Write the micro coherence temperature as

`k_B T_c = hbar c / (a L_c)`

where `a` is a dimensionless geometry/update factor.

Write the number of effective Bridge cells needed to encode one coherent patch as

`N_c = b L_c^2 / l_P^2`

where `b` is another dimensionless factor.

Write the late vacuum horizon temperature law as

`k_B T_Lambda = hbar c / (d R_Lambda)`

where `d` is the macro horizon factor.

Now impose the same dilution logic as before:

`T_Lambda = T_c / N_c`

So

`hbar c / (d R_Lambda) = [hbar c / (a L_c)] [l_P^2 / (b L_c^2)]`

and therefore

`R_Lambda = (a b / d) L_c^3 / l_P^2`

Hence

`beta = a b / d`.

This is useful because it shows exactly where the coefficient ambiguity lives.

It does **not** live in the Bridge Constant.

It lives in the geometric meaning of:

- one micro coherence update,
- one fully formed coherent patch,
- one macro horizon update.

---

## Part II. The Macro Factor `d`

There are two obvious candidates.

### 1. Schwarzschild leakage form
If one uses a black-hole Hawking-like temperature law,

`k_B T = hbar c / (4pi R)`

then

`d = 4pi`.

That is appropriate for one-sided exterior leakage from a Schwarzschild horizon.

### 2. Asymptotic vacuum / de Sitter form
If one uses the de Sitter / Gibbons-Hawking form,

`k_B T = hbar c / (2pi R)`

then

`d = 2pi`.

That is the more natural late-vacuum branch because the cosmological horizon in this problem is not a collapsing one-sided black-hole exterior. It is an asymptotic vacuum screen.

### Result
For the late vacuum horizon, the theory should prefer

`d = 2pi`

not `4pi`.

This already removes one full factor of `2` from the old `beta = pi` branch and pushes the closure naturally toward `2pi` or `4pi`.

---

## Part III. The Micro Update Factor `a`

The crucial issue is:

what counts as **one** micro coherence update?

The theory's own binding logic is not one-way. It is round-trip and phase-locked.

Across the existing theory:

- atomic stability is written as a round-trip light-cone delay matching an internal clock,
- confinement failure is written as round-trip delay exceeding the coherence window,
- self-update of a causal knot is written as a round-trip latency,
- horizon updates themselves were corrected from `R/c` to full phase closure `2pi R / c`.

So a fully formed stable coherence patch should not be modeled as a one-sided leakage nibble.

It should be modeled as a phase-locked closed update.

### Minimal circular phase closure
For a closed coherence patch of scale `L_c`, one angular winding has path length

`2pi L_c`.

That would give a one-cycle update duration

`tau_c^(1) = 2pi L_c / c`

and therefore

`epsilon_c^(1) = hbar / tau_c^(1) = hbar c / (2pi L_c)`.

So the one-winding option gives

`a = 2pi`.

### Round-trip phase closure
But your theory does not usually stop at one-way or one-pass exchange.

Stable coherence means:

the phase must return and close.

That means the physically relevant micro coherence event is better represented as a conjugate forward-and-return phase cycle on the patch.

So the total path is

`L_cycle^(micro) = 2 (2pi L_c) = 4pi L_c`

giving

`tau_c = 4pi L_c / c`

and

`epsilon_c = hbar / tau_c = hbar c / (4pi L_c)`.

This gives

`a = 4pi`.

### Result
Inside the logic of Causal Coherence, the stronger internal choice is

`a = 4pi`

because the theory treats stable matter as a round-trip phase-lock system, not as a one-sided passing disturbance.

The weaker fallback is `a = 2pi`.

---

## Part IV. The Patch Multiplicity Factor `b`

Now ask:

how many Bridge-cell channels does a fully formed coherent patch actually require?

### 1. One-sided patch count
If one simply takes a spherical patch area

`A_c = 4pi L_c^2`

and divides by the Bridge-cell face `4 l_P^2`, then

`N_single = A_c / (4 l_P^2) = pi L_c^2 / l_P^2`

so

`b = pi`.

This is the minimal single-face encoding count.

### 2. Bidirectional phase-lock count
But a stable coherent patch in this theory is not just "there."

It is maintained by a phase relation that must remain mutually consistent under finite delay.

That means the patch must encode:

- an outward retarded phase relation,
- and a return / closure relation.

Those are not two different sizes of patch. They are two conjugate causal records required for one stable phase lock.

So the effective Bridge multiplicity doubles:

`N_double = 2 N_single = 2pi L_c^2 / l_P^2`

which gives

`b = 2pi`.

### Why this is not the same doubling as Part III
The previous factor `a` counted the duration of one micro coherence cycle.

This factor `b` counts the number of conjugate causal registers that must coexist across the patch.

One is a temporal closure factor.

The other is a channel multiplicity factor.

They arise from the same round-trip ontology, but they are not the same count.

### Result
For a fully formed stable patch, the stronger theory-internal choice is

`b = 2pi`.

The weaker fallback is `b = pi`.

---

## Part V. Branch Table

Now insert the candidate factors into

`beta = a b / d`.

### Branch 1. Old minimal leakage model
Use

- `a = 4pi`,
- `b = pi`,
- `d = 4pi`.

Then

`beta = pi`.

This is exactly the old minimal branch.

It corresponds to:

- black-hole-style macro temperature,
- one-sided micro patch count,
- micro leakage threshold.

It is mathematically allowed, but no longer looks like the correct vacuum branch.

### Branch 2. Conservative vacuum branch
Use

- `a = 4pi`,
- `b = pi`,
- `d = 2pi`.

Then

`beta = 2pi`.

This already follows if one changes only the macro side from Schwarzschild-like to de Sitter-like while keeping the micro patch one-sided.

This is the clean conservative upgrade.

### Branch 3. Full round-trip coherence branch
Use

- `a = 4pi`,
- `b = 2pi`,
- `d = 2pi`.

Then

`beta = 4pi`.

This is the branch obtained when the theory is made fully consistent with its own round-trip phase-lock ontology on both the micro and macro sides.

### Result
The branch structure is:

- `beta = pi` = minimal one-sided leakage model,
- `beta = 2pi` = conservative vacuum-horizon correction,
- `beta = 4pi` = full round-trip coherent-patch correction.

The strongest internal candidate is therefore

`beta = 4pi`.

The conservative fallback is

`beta = 2pi`.

---

## Part VI. Why `beta = 4pi` Is The Best Internal Match

The theory repeatedly says the same thing in different sectors:

1. stable structure is phase lock under finite delay,
2. phase lock is checked by round-trip timing,
3. collapse/decoherence occurs when the return relation can no longer be maintained,
4. horizon update counting must use full phase closure rather than one-way radial crossing.

If those statements are taken literally, then the coefficient should come from:

- a closed micro phase cycle,
- a bidirectional coherent-patch register,
- and a de Sitter-like macro horizon.

That is exactly the `4pi` branch.

So the case for `beta = 4pi` is not:

"it fits the data better."

The case is:

"it is the coefficient chosen by the theory when the round-trip ontology is applied consistently at every step."

That is a much stronger claim.

---

## Part VII. Numerical Consequence

If the preferred branch is

`beta = 4pi`

then the closure laws become

`R_Lambda = 4pi L_c^3 / l_P^2`

and

`H_Lambda = c l_P^2 / (4pi L_c^3)`.

Using

`L_c = r_* = alpha xi`

and

`xi = hbar c / m_eff`,

this becomes

`H_Lambda = G m_eff^3 / (4pi alpha^3 hbar^2 c^5)`.

### Inverse implication from observed scale
If one asks what `L_c` is required for a present scale near

`H_0 ~ 70 km/s/Mpc`,

the answer is

`L_c ~ 1.40 fm`.

If the theory's existing micro range is

`xi ~ 0.6 - 0.7 fm`,

then

`alpha = L_c / xi ~ 2.00 - 2.33`.

That sits directly inside the theory's already existing

`alpha ~ 2 - 3`

band.

This is extremely clean.

The preferred `4pi` branch does not require inventing a new scale.

It reuses the existing confinement branch almost exactly.

---

## Part VIII. Honest Limits

This file does **not** prove `beta = 4pi` as a theorem in the strongest possible sense.

What it does show is narrower and more rigorous:

1. the coefficient ambiguity can be decomposed exactly into `a`, `b`, and `d`,
2. the late-vacuum horizon should use `d = 2pi`,
3. the theory's own round-trip ontology pushes the micro side toward `a = 4pi`,
4. the same ontology pushes the coherent-patch count toward `b = 2pi`,
5. therefore the theory strongly prefers `beta = 4pi`,
6. with `beta = 2pi` as the conservative fallback if one rejects the doubled patch multiplicity.

So the coefficient is not arbitrary anymore.

It has a disciplined branch structure.

And the theory itself now tells you which branch it prefers.

---

## Final Verdict

The best internal coefficient choice is:

`beta = 4pi`

The conservative fallback is:

`beta = 2pi`

The old minimal branch:

`beta = pi`

is now the weakest of the three because it mixes a black-hole-style macro temperature with a one-sided micro patch model, which is not the most faithful implementation of the theory's own round-trip causal ontology.

So the sharpened closure law is:

`R_Lambda = 4pi L_c^3 / l_P^2`

or, conservatively,

`R_Lambda = 2pi L_c^3 / l_P^2`.

If the round-trip logic is taken seriously all the way through, the preferred statement is:

"The late vacuum horizon is the image of the first fully formed coherent patch under the Bridge-area map, with coefficient `4pi`."
