# Causal Horizon `beta = 4pi`: v2.1 Proof Attempt

## Status

This is a proof-attempt paper.

It does **not** claim that `beta = 4pi` has been proven from `P0` alone.

It attempts something narrower and more useful:

1. isolate the exact assumptions needed for `beta = 4pi`,
2. show that those assumptions are not arbitrary numerical fitting,
3. convert the older beta preference into a conditional theorem,
4. expose the remaining point where a hostile reviewer can still attack.

The target is the micro-to-macro horizon law:

`R_Lambda = beta L_c^3 / l_P^2`.

The desired branch is:

`beta = 4pi`.

---

## Part I. Starting Point

The earlier closure files already established the branch form:

`R_Lambda = beta L_c^3 / l_P^2`,

where:

- `L_c` is the first fully formed stable coherence patch,
- `l_P^2` is the Bridge/Planck area,
- `beta` is the remaining order-one geometry/update coefficient.

The beta attack factorized the coefficient as:

`beta = a b / d`.

The three factors are:

- `a`: micro coherence update path factor,
- `b`: coherent patch register multiplicity factor,
- `d`: macro horizon phase-temperature factor.

So the problem becomes:

prove or justify:

`a = 4pi`,

`b = 2pi`,

`d = 2pi`.

Then:

`beta = (4pi)(2pi)/(2pi) = 4pi`.

---

## Part II. General Dilution Derivation

Define the micro coherence temperature scale by a phase-cycle time:

`k_B T_c = hbar c / (a L_c)`.

Define the macro horizon temperature/update scale by:

`k_B T_Lambda = hbar c / (d R_Lambda)`.

Define the effective coherent patch register count as:

`N_c^eff = b L_c^2 / l_P^2`.

The core dilution statement is:

`T_Lambda = T_c / N_c^eff`.

Substitute:

`hbar c / (d R_Lambda) = [hbar c / (a L_c)] [l_P^2 / (b L_c^2)]`.

Cancel `hbar c`:

`1 / (d R_Lambda) = l_P^2 / (a b L_c^3)`.

Therefore:

`R_Lambda = (a b / d) L_c^3 / l_P^2`.

So:

`beta = a b / d`.

This part is algebraic.

The only question is whether the theory forces the factors.

---

## Part III. Macro Horizon Factor: `d = 2pi`

The macro horizon update in this branch is not a one-way leakage time.

It is a real Lorentzian phase-cycle time around a causal horizon:

`tau_Lambda = 2pi R_Lambda / c`.

Therefore:

`epsilon_Lambda = hbar / tau_Lambda = hbar c / (2pi R_Lambda)`.

So the macro factor is:

`d = 2pi`.

### Status

This is strong inside the framework because the same paper already uses real phase-cycle time in the horizon energy derivation:

`tau = 2pi R / c`.

If one rejects `d = 2pi`, one is no longer using the same Lorentzian phase-cycle horizon rule that produced the horizon energy law.

So in the v2.1 branch:

`d = 2pi`

is treated as fixed by horizon phase-cycle consistency.

---

## Part IV. Micro Coherence Update Factor: `a = 4pi`

A stable coherent patch is not defined by one-way signal escape.

It is defined by maintained retarded relation.

Maintained retarded relation requires two operations:

1. outbound update from one side of the patch to the other,
2. returned compatibility update confirming that the relation still closes.

A one-way path can transmit information.

It cannot by itself establish sustained mutual coherence.

So the patch update must be a closed retarded relation, not a one-sided leakage.

For a fully formed patch with scale `L_c`, the minimal closed phase-update time is taken as:

`tau_c = 4pi L_c / c`.

Then:

`k_B T_c = hbar / tau_c = hbar c / (4pi L_c)`.

Therefore:

`a = 4pi`.

### Why this is not just adding a factor by hand

The one-way branch would use:

`a = 2pi`.

But `a = 2pi` describes a single phase loop without enforcing reciprocal retarded coherence.

The Causal Coherence ontology says stable structure is not one-way propagation.

Stable structure is maintained mutual update.

Therefore the closed coherence patch needs the round-trip phase relation.

That is the reason for:

`a = 4pi`.

### Status

This is the first serious pressure point.

The v2.1 proof attempt can argue that `a = 4pi` is required by mutual coherence, but a future formal proof should express this as an operator or action condition rather than as verbal phase bookkeeping.

---

## Part V. Coherent Patch Multiplicity Factor: `b = 2pi`

The patch register is not merely an undirected area tile count.

A fully formed coherent patch carries:

1. spatial Bridge-face resolution,
2. phase-address registration around the closed patch.

The one-sided area branch would use:

`b = pi`.

That corresponds to the ordinary spherical area count:

`A_c / (4 l_P^2) = pi L_c^2 / l_P^2`.

But the fully coherent patch branch must carry the same bidirectional phase-lock logic used in Part IV.

A one-sided patch count says:

"how many area cells resolve the patch?"

The bidirectional coherent-register count says:

"how many cells participate in maintaining a closed retarded phase relation?"

That adds the second orientation of the register relation and gives:

`b = 2pi`.

### Why this is not the same doubling as `a`

The `a` factor counts the time/update path needed to close the micro coherence cycle.

The `b` factor counts the effective register multiplicity of the coherent patch once that cycle must be maintained as a stable object.

One is temporal/path closure.

The other is register/area participation.

They are related by ontology, but they are not the same degree of freedom.

### Status

This is the second serious pressure point.

If a critic rejects bidirectional patch register multiplicity, the theory falls back to:

`b = pi`

and therefore:

`beta = 2pi`.

So the exact `4pi` branch depends most strongly on proving this factor.

---

## Part VI. Conditional Theorem

### Theorem

If the late vacuum horizon uses real Lorentzian phase-cycle time,
if a stable micro coherence patch requires reciprocal closed retarded update,
and if the fully formed coherent patch register is bidirectional rather than one-sided,
then:

`beta = 4pi`.

### Proof

From the factorization:

`beta = a b / d`.

The three branch commitments give:

`a = 4pi`,

`b = 2pi`,

`d = 2pi`.

Therefore:

`beta = (4pi)(2pi)/(2pi)`.

Cancel `2pi`:

`beta = 4pi`.

Therefore:

`R_Lambda = 4pi L_c^3 / l_P^2`.

QED, conditional on the three phase/register assumptions.

---

## Part VII. What This Improves Over v2

The older v2 statement was:

`beta = 4pi` is the preferred branch.

The v2.1 statement is sharper:

`beta = 4pi` follows if and only if the theory consistently applies full round-trip causal coherence to both the micro update path and the coherent patch register, while retaining the `2pi` Lorentzian phase-cycle horizon.

That makes the issue precise.

A critic must now reject one of these:

1. `d = 2pi` horizon phase-cycle time,
2. `a = 4pi` reciprocal micro coherence update,
3. `b = 2pi` bidirectional coherent-patch register multiplicity.

The weakest remaining target is `b = 2pi`.

---

## Part VIII. Consequence For The v2 Counting Lemma

With:

`beta = 4pi`,

the v2 lemma follows:

`R_Lambda = 4 N_c L_c`,

`S_Lambda = 16 N_c^3`.

But this paper does not pretend those identities are unconditional.

Their status becomes:

valid preferred-branch consequences of full round-trip causal-register closure.

---

## Final Verdict

This paper does not yet prove `beta = 4pi` from `P0` alone.

It does give the cleanest v2.1 proof envelope:

`beta = 4pi`

is forced by the simultaneous commitments:

- macro horizon phase-cycle time: `d = 2pi`,
- reciprocal micro coherence update: `a = 4pi`,
- bidirectional coherent-patch register: `b = 2pi`.

The next hard proof target is to derive the bidirectional patch register factor `b = 2pi` from an explicit causal-register operator or action-counting statement.
