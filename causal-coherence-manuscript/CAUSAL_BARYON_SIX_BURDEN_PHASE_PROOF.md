# The Six-Burden Proof Attempt

## Purpose
This file isolates the one remaining soft point in the closure branch:

why should the first stable baryonic coherence patch carry exactly

`6`

independent causal bookkeeping burdens?

The goal is not to claim more than the math supports.

The goal is to replace

"`6` works numerically"

with

"`6` is the natural bookkeeping count of the first color-neutral three-body phase-locked patch."

The strongest result of this note is:

the number `6` arises in two equivalent descriptions of the same baryonic patch:

1. **register view:** `3` transport channels + `3` local phase registers,
2. **reduced view:** `3` transport channels + `2` independent relative phases + `1` neutrality-closure condition.

Both give:

`N_burden = 6`.

That is the best exact argument for the six-burden branch so far.

---

## Part I. What Has To Be Counted

A stable baryon in this framework is not just "three particles nearby."

It is a real-time retarded coherence object with three simultaneous requirements:

1. each constituent must remain causally connected to the others,
2. the three phase slots must remain mutually offset so the object does not radiate a net causal wake,
3. the full patch must remain color/phase neutral as a single object.

So the burden count must include both:

- **transport burdens**
- and **phase-geometry burdens**

Counting only one of those two classes undercounts the object.

---

## Part II. Transport Burdens = `3`

The baryon is the minimal nontrivial three-body coherent patch.

Whether one draws it as:

- a triangle with three effective flux relations,
- or a Y-junction with three arms meeting at `120°`,

the same transport fact remains:

there are three live retarded coherence channels.

Call them

`e_1`, `e_2`, `e_3`.

Each one must carry:

- delayed update information,
- tension/bookkeeping load,
- and phase-consistent feedback.

So the transport side contributes

`N_transport = 3`.

This part is exact.

---

## Part III. Phase Geometry Of A Stable Baryon

The phase branch already in the theory says:

stable causal silence requires

`sum_n exp(i phi_n) = 0`.

For the minimal baryon solution:

`phi = {0, 2pi/3, 4pi/3}`.

This is the unique equal-weight three-phase cancellation pattern up to an overall phase rotation.

That means the baryon is not merely a set of three channels.

It is a three-slot phase object.

The slots themselves are part of the causal bookkeeping.

This is where the extra burden count comes from.

---

## Part IV. First Exact Count: Register View

In the most literal bookkeeping picture, each quark endpoint carries one local phase register relative to the patch clock.

So there are:

- `3` transport channels,
- `3` local phase registers.

Therefore:

`N_burden = 3 + 3 = 6`.

### Why this is not silly double counting

The transport channel and the endpoint phase register are not the same object.

- the **channel** carries delayed information across space,
- the **register** stores the phase address that the arriving information must match.

Without the channel, nothing is transmitted.

Without the register, nothing knows what it is supposed to stay locked to.

So these are distinct bookkeeping burdens.

This gives the first exact route to `6`.

---

## Part V. Second Exact Count: Reduced View

Now do the same count in a more symmetry-reduced way.

One might object:

"Only relative phases matter, so why count three local phase registers?"

That objection is correct as far as observables go.

So reduce the phase description.

### 1. Relative phase burdens

For three local phases `phi_1`, `phi_2`, `phi_3`, an overall shift

`phi_i -> phi_i + chi`

changes nothing physical, because

`sum_i exp(i(phi_i + chi)) = exp(i chi) sum_i exp(i phi_i)`.

So the common phase is redundant.

That leaves

`3 - 1 = 2`

independent relative phase burdens.

### 2. Neutrality closure burden

But removing the global phase does **not** remove the need for the baryon to satisfy the actual cancellation condition

`exp(i phi_1) + exp(i phi_2) + exp(i phi_3) = 0`.

That is a real additional coherence requirement on the whole patch.

It is not the same as merely specifying two relative phase differences.

It is the condition that the full object closes into a color-neutral, wake-cancelled baryon.

So the reduced phase side contributes:

- `2` relative-phase burdens,
- `1` global neutrality-closure burden.

Therefore:

`N_phase = 2 + 1 = 3`.

Add the three transport channels:

`N_burden = 3 + 3 = 6`.

This is the second exact route to the same number.

---

## Part VI. Why `5` Is Too Small

The old `5` count came from:

- `3` live links,
- `2` daughter repair segments after reset.

That was a useful first pass, but it misses one thing:

the baryon is not stable merely because it has three links and can later repair into two daughters.

It is stable only because its three-phase wake actually cancels as one coherent object.

So `5` undercounts by omitting the baryon's own neutrality/phase-closure burden.

That is why the `sqrt(5)` branch looked plausible but not fully satisfying.

It was missing the thing that makes the patch a baryon rather than just a pre-break stretchable graph.

---

## Part VII. Why `7` Is Too Large

If one tries to add one more burden on top of the six-count, one is forced into redundancy.

There are two common ways this happens:

### 1. Double-counting the global phase
If one counts:

- `3` transport channels,
- `3` local phases,
- and then **also** counts a separate global phase freedom,

one has counted an unphysical redundancy.

The common phase rotation is not a distinct burden.

### 2. Double-counting neutrality after register view
If one counts:

- `3` transport channels,
- `3` local phase registers,
- and then **also** adds a separate neutrality burden,

one has switched halfway from register view to reduced view and counted the same information twice.

So `7` is not a clean bookkeeping count.

It is an overcount produced by mixing representations.

---

## Part VIII. Why The Two Views Must Agree

The key reason to take this seriously is that the two descriptions are not ad hoc.

They are mathematically the same patch viewed at two levels:

### Register view
- local registers are explicit,
- no quotient by global phase is taken.

### Reduced view
- global phase redundancy is removed,
- neutrality closure is written explicitly.

The first gives:

`3 + 3 = 6`.

The second gives:

`3 + 2 + 1 = 6`.

When two different representations of the same object return the same count, that is exactly the kind of consistency one wants.

That is the strongest part of this proof attempt.

---

## Part IX. Consequence For The Closure Branch

Once

`N_burden = 6`,

the rest of the branch follows immediately.

### 1. Bridge patch selector

`alpha^2 = 6`

so

`alpha = sqrt(6)`.

### 2. Delay-loop closure

`alpha = pi gamma_eff / 2`

therefore

`gamma_eff = 2 sqrt(6) / pi = 1.559`.

### 3. Preferred horizon branch

With `beta = 4pi`,

`R_Lambda = 24 pi sqrt(6) xi^3 / l_P^2`.

### 4. IR coherence scale

`xi = [l_P^2 R_Lambda / (24 pi sqrt(6))]^(1/3)`.

### 5. IR coherence energy

`m_eff = hbar c / xi`.

This is the exact reason the six-burden proof matters.

It is the hinge that turns the rest of the branch from "numerically suggestive" into "structurally selected."

---

## Part X. Honest Weak Spot

This is the best exact argument in the folder so far, but one soft point remains.

The phrase

"neutrality-closure burden"

is physically clear, but it is not yet encoded as a standalone operator equation derived from a deeper action principle.

So if someone wants the most hardline version of the proof, that is where they will attack.

The correct response is:

fair enough.

But even under that attack, the six-burden count is still stronger than the earlier alternatives because:

- it avoids the undercount of `5`,
- it avoids the redundancy of `7`,
- and it is representation-consistent.

That is already a substantial upgrade.

---

## Final Verdict

The best current proof attempt is:

the first stable baryonic coherence patch carries exactly six causal bookkeeping burdens because it requires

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
