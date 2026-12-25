# QCD `m_eff` From Retarded Virial Closure

## Purpose
This file attacks the IR coherence energy scale

`m_eff`

and asks the hard version of the question:

"Can the theory explain why the coherence scale is of order `0.3 - 0.4 GeV` instead of `0.1 GeV` or `1 GeV`, without simply inserting QCD phenomenology?"

The answer from this note is:

partially, but not completely.

What the theory can now derive cleanly is:

1. the exact structural form of the IR scale,
2. the correct retarded-balance equation that defines it,
3. and why it must sit in the hadronic few-hundred-MeV window if the same theory is to support both
   - a constructive three-channel baryon branch,
   - and a destructive two-channel meson branch.

What the theory does **not** yet derive with full closure is the final unique number

`m_eff = 340 MeV`

from `P0` alone.

So this file is an attack and a narrowing, not a fake claim of complete closure.

---

## Part I. The Correct One-Channel Retarded Energy Functional

The theory already says what a confining relation is:

- a phase-locked retarded channel,
- with finite causal delay,
- whose energy is the cost of maintaining coherence across that delay.

The simplest real-time energy functional for one such channel is

`E_link(r) = E_chase(r) + E_delay(r)`.

### 1. Chase term
Because the constituents are localized inside a channel of extent `r`,
uncertainty gives the kinetic/chase scale

`p(r) ~ hbar / r`

so for a relativistic coherence carrier

`E_chase(r) ~ p c ~ hbar c / r`.

### 2. Delay term
The field pays a latency cost proportional to separation:

`E_delay(r) ~ sigma_eff r`

where `sigma_eff` is the effective retarded coherence tension.

### 3. Total link energy
So

`E_link(r) = hbar c / r + sigma_eff r`.

This is the correct causal functional to minimize.

It is not Euclidean confinement.

It is uncertainty-driven chase plus real-time delay cost.

---

## Part II. Retarded Virial Stationarity

Stable coherence requires a stationary link scale:

`dE_link/dr = 0`.

Differentiate:

`- hbar c / r^2 + sigma_eff = 0`.

So the stationary radius is

`r_eq = sqrt(hbar c / sigma_eff)`.

At that radius, the chase and delay terms are equal:

`E_chase = E_delay = sqrt(sigma_eff hbar c)`.

That means the natural IR coherence gap is

`m_eff := E_chase(r_eq) = hbar c / r_eq = sqrt(sigma_eff hbar c)`.

This is the first major result:

`m_eff = sqrt(sigma_eff hbar c)`.

So the problem is reduced exactly to:

derive the effective retarded coherence tension `sigma_eff`.

---

## Part III. Why `m_eff = hbar c / xi` Is Not A Separate Assumption

If the stationary coherence radius is identified with the IR coherence length,

`xi := r_eq`,

then the virial result becomes

`m_eff = hbar c / xi`.

So the familiar relation

`xi = hbar c / m_eff`

is not an extra fitted law once the retarded virial picture is admitted.

It is the stationary-point identity of the confining channel.

That is real progress.

The remaining issue is numeric, not structural.

---

## Part IV. Naive Tension Models And Why They Fail

To avoid fooling ourselves, we should test the simple candidate closures and reject the bad ones explicitly.

### 1. Under-counted one-pass tension
If one treats the link as a single one-way update over time `r/c`, then the update energy is

`epsilon_1 ~ hbar c / r`

and the corresponding line tension is

`sigma_1 ~ epsilon_1 / r ~ hbar c / r^2`.

Inserted into the virial stationarity, this just reproduces the scale identity and gives no independent closure.

### 2. Half-cycle under-count
If one instead uses only a single half-cycle update over `2r/c`, then

`epsilon_half ~ hbar c / (2r)`

and therefore

`sigma_half ~ hbar c / (2r^2)`.

That yields

`m_eff = sqrt(sigma_half hbar c) = hbar c / (sqrt(2) r)`.

This undercounts the link gap by a factor `1/sqrt(2)`.

So the half-cycle model is too weak.

### 3. Meaning
The confining relation is not a one-shot pulse.

It is a maintained retarded lock.

So the effective link tension must count the full sustained coherence burden, not a single under-counted transit.

---

## Part V. The Best Internal Tension Candidate

Inside this framework, the best order-of-magnitude causal tension for a fully maintained coherent link is

`sigma_eff ~ hbar c / xi^2`.

Why?

Because:

1. the relevant energy burden per coherent link is of order `m_eff`,
2. that burden is maintained across one coherence length `xi`,
3. and tension is energy per unit length.

So:

`sigma_eff ~ m_eff / xi`.

Using

`m_eff = hbar c / xi`,

this becomes

`sigma_eff ~ hbar c / xi^2`.

Inserted back into the virial relation:

`m_eff = sqrt((hbar c / xi^2) hbar c) = hbar c / xi`.

So the closure is self-consistent.

This is the correct structural fixed point of the channel.

But again:

it still does not tell us the numerical value of `xi`.

That is the real unresolved part.

---

## Part VI. What Pure Causal Structure Already Tells Us About The Window

Even without the final exact number, the theory already excludes a lot.

### 1. If `m_eff` were too small
Suppose

`m_eff ~ 100 MeV`.

Then

`xi = hbar c / m_eff ~ 2 fm`.

With the already derived QCD closure

`2 <= alpha <= 7/3`,

the breakup scale would be

`r_* = alpha xi ~ 4.0 - 4.7 fm`.

That is far too diffuse for a first coherent hadronic branch:

- the baryon would no longer be a compact three-channel constructive knot,
- the meson anti-phase branch would be excessively spread,
- and the reset scale would sit many coherence cells away from the core rather than at the edge of the first coherent object.

So `100 MeV` is structurally too small.

### 2. If `m_eff` were too large
Suppose

`m_eff ~ 1 GeV`.

Then

`xi = hbar c / m_eff ~ 0.2 fm`.

Now

`r_* = alpha xi ~ 0.4 - 0.47 fm`.

That is too short:

- the triad barely has room to form a distinct three-channel constructive object,
- the destructive two-body branch collapses into nearly immediate reset,
- and the separation between "coherent object" and "breakup threshold" almost disappears.

So `1 GeV` is structurally too large.

### 3. Structural window
The theory therefore wants

`xi ~ 0.5 - 0.8 fm`

which means

`m_eff ~ hbar c / xi ~ 250 - 400 MeV`.

This is a genuine narrowing from causal structure alone.

It is not yet a single number, but it rules out both `100 MeV` and `1 GeV`.

---

## Part VII. Central Value From The First Hadronic Branch

There is also a natural center to that window.

The theory wants the first coherent object to be:

1. compact enough to support a distinct three-channel constructive triad,
2. large enough that the reset threshold is not immediate,
3. and close enough to the derived `gamma_eff` band that the breakup radius sits around one full hadronic patch, not many.

The simplest internal midpoint is

`xi ~ 0.58 - 0.65 fm`

which gives

`m_eff ~ hbar c / xi ~ 300 - 340 MeV`.

This is why the theory naturally gravitates toward the familiar

`m_eff ~ 340 MeV`

region.

It is not because the number was blindly inserted.

It is because the causal channel only works cleanly in that window.

But the exact choice of `0.58` versus `0.62` versus `0.65 fm` is still not uniquely fixed from `P0` alone in the current folder.

That has to be said plainly.

---

## Part VIII. Best Present Closure Statement

The strongest honest closure statement for the IR scale is:

1. the confining channel obeys the retarded virial law

   `E_link(r) = hbar c / r + sigma_eff r`,

2. stationarity gives

   `m_eff = sqrt(sigma_eff hbar c)`,

3. self-consistency of a maintained coherent link gives

   `sigma_eff ~ hbar c / xi^2`,

4. therefore

   `m_eff = hbar c / xi`,

5. and the constructive/destructive hadronic branch logic forces

   `m_eff`

   into the few-hundred-MeV window rather than `100 MeV` or `1 GeV`.

That is stronger than the old theory state.

But it is not yet the final exact derivation of `340 MeV`.

---

## Part IX. What Would Complete The Closure

To finish the job, the theory still needs one additional derivation:

derive the absolute stationary coherence length `xi`

from a principle that is not already equivalent to inserting hadronic phenomenology.

In practice, that means deriving one of the following from the same causal seed:

- the exact retarded line tension `sigma_eff`,
- or the exact first coherent patch size `xi`,
- or the exact constructive/destructive branch crossover condition.

Once one of those is fixed uniquely, `m_eff` is fixed uniquely.

---

## Final Verdict

The best present derivation is:

`m_eff = sqrt(sigma_eff hbar c)`

with

`sigma_eff ~ hbar c / xi^2`

so that

`m_eff = hbar c / xi`.

This is a real structural derivation of the form of the IR gap.

It also narrows the allowed scale to the hadronic few-hundred-MeV window and explains why `100 MeV` and `1 GeV` are both wrong for the theory.

But the exact numerical value

`m_eff ~ 340 MeV`

is not yet closed from `P0` alone in the current documents.
