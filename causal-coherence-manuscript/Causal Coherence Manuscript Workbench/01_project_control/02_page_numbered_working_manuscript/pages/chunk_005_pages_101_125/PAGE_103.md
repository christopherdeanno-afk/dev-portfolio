# Page 103

Chunk: `chunk_005_pages_101_125`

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
