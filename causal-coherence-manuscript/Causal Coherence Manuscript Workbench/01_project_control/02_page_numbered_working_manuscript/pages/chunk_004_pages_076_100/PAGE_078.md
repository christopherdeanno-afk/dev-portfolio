# Page 078

Chunk: `chunk_004_pages_076_100`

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
