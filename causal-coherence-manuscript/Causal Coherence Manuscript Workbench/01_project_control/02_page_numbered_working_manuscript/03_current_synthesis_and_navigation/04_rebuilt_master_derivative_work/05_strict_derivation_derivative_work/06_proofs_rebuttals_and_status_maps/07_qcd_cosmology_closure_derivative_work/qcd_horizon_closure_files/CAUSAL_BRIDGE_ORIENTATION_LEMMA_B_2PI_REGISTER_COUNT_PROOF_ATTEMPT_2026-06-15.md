# Causal Bridge Orientation Lemma: `b = 2pi` Register Count Proof Attempt

## Status

This is a proof-attempt lemma for the current `v.4` frontier.

It does not claim to finish the derivation from `P0` alone.

It attempts to sharpen the hardest remaining part of the `beta = 4pi` proof:

`b = 2pi`.

The target is to show that `b = 2pi` is not a fitted coefficient and not lucky algebra.

It follows if the Bridge Constant is treated as an oriented causal-update register rather than as a passive geometric area tile.

---

# Part I. Provenance And Framing

The Bridge Constant is Deanno-originated.

It is not a downstream patch inserted after the QCD/horizon closure was built.

The architecture of the theory is:

`Bridge Constant -> causal update cell -> Bridge/Planck face count -> coherent patch register count -> micro-to-macro horizon closure`

not:

`horizon equation -> missing coefficient -> plug in Bridge Constant`.

The standard expression:

`B = hbar G / c^4`

is the later conventional-constant expression of the Bridge object.

The theory's claim is that `B` is the structural crossing object linking:

- quantum action,
- gravity,
- causal update,
- horizon counting.

Since:

`l_P^2 = hbar G / c^3`,

we have:

`l_P^2 = cB`.

So the spatial face of the Bridge is the Planck area.

The horizon/register count uses the effective screen cell:

`4 l_P^2`,

which is the standard quarter-area normalization used throughout the current workbench.

This lemma does not attempt to rederive the quarter-area factor.

It asks a narrower question:

once the Bridge screen cell is admitted, does causal orientation force the doubled coherent register count?

---

# Part II. The Target

The `v.4` beta proof uses:

`R_Lambda = beta L_c^3 / l_P^2`.

The coefficient is factorized as:

`beta = a b / d`.

The preferred branch needs:

- `a = 4pi`,
- `b = 2pi`,
- `d = 2pi`.

Then:

`beta = (4pi)(2pi)/(2pi) = 4pi`.

The remaining hard point is:

`b = 2pi`.

The base one-screen count is:

`N_single = A_c / (4 l_P^2)`.

For a spherical coherent patch:

`A_c = 4pi L_c^2`.

Therefore:

`N_single = pi L_c^2 / l_P^2`.

That base geometry gives the `pi`.

The proof frontier is the extra factor of `2`.

---

# Part III. Key Distinction

Spatial Bridge geometry alone gives:

`N_single = pi L_c^2 / l_P^2`.

It does not by itself give:

`N_dir = 2pi L_c^2 / l_P^2`.

The doubling requires the causal part of the theory:

1. the Bridge cell is an update register, not merely a spatial tile,
2. real physical update is Lorentzian and time-oriented,
3. separated relation is retarded,
4. stable coherence requires mutual retarded maintainability.

So the current claim is:

`Bridge geometry + Lorentzian retarded orientation -> b = 2pi`.

Not:

`unoriented area geometry alone -> b = 2pi`.

---

# Part IV. Register Orientation Principle

## Principle

A physical Bridge register between separated states is an ordered causal update record.

It has the form:

`source_past -> receiver_now`.

Equivalently, for two separated constituents `i` and `j`, the two update facts are:

`i receives j_past`

and:

`j receives i_past`.

These are not the same physical fact.

They differ by:

- source event,
- receiving event,
- local past light cone,
- retarded time,
- phase correction direction,
- update bookkeeping role.

Because the theory denies a true global present, there is no physical operation that identifies these two directed records as one undirected relation.

Identifying them would silently reintroduce the instantaneous symmetric relation that Causal Coherence forbids.

---

# Part V. Bridge Cell As Oriented Causal Plaquette

The Bridge Constant has units of length times time.

It is not just a two-dimensional spatial area in the theory's ontology.

Its spatial face is:

`cB = l_P^2`.

But the object itself carries causal-update meaning.

That means a Bridge cell should be treated as a causal plaquette:

- spatial face: `l_P^2`,
- screen-normalized face: `4 l_P^2`,
- update direction: past-to-future causal orientation.

For a static geometric area count, one may count one screen face.

For a coherent causal register count, each face must be able to participate in both directions of retarded compatibility:

- outward/source orientation,
- return/conjugate orientation.

These are not two copies of the same undirected tile.

They are the two ordered causal records required for stable mutual relation.

---

# Part VI. Lemma Statement

## Bridge Orientation Lemma

If:

1. the Bridge Constant is the primitive causal update cell,
2. the effective screen cell count is `A / (4 l_P^2)`,
3. separated physical relation is retarded and time-oriented,
4. stable coherence requires mutual retarded maintainability,
5. a Bridge screen cell is a causal register rather than a passive area tile,

then a fully formed coherent patch carries two oriented register records per base screen cell.

Therefore:

`N_dir = 2 N_single`.

For a spherical patch of radius `L_c`:

`N_single = pi L_c^2 / l_P^2`,

so:

`N_dir = 2pi L_c^2 / l_P^2`.

In the `v.4` notation:

`N_c^eff = b L_c^2 / l_P^2`.

Thus:

`b = 2pi`.

---

# Part VII. Proof

Start with the admitted Bridge screen count:

`N_single = A_c / (4 l_P^2)`.

For the coherent patch:

`A_c = 4pi L_c^2`.

So:

`N_single = 4pi L_c^2 / (4 l_P^2)`.

Therefore:

`N_single = pi L_c^2 / l_P^2`.

This is an unoriented screen count.

Now impose Causal Coherence's retarded ontology.

A stable relation between separated regions cannot be represented by one undirected fact:

`i -- j`.

It must be represented by two ordered retarded facts:

`i <- j_past`

and:

`j <- i_past`.

If only one direction exists, the relation is one-way drive, not mutual coherence.

If the two directions are identified as one fact, the model assumes an instantaneous common present.

Therefore each base Bridge screen cell used as a coherent register contributes two oriented causal records.

So:

`N_dir = 2 N_single`.

Substitute:

`N_dir = 2 [pi L_c^2 / l_P^2]`.

Therefore:

`N_dir = 2pi L_c^2 / l_P^2`.

Since:

`N_c^eff = b L_c^2 / l_P^2`,

we identify:

`b = 2pi`.

QED, conditional on the Bridge-register orientation principle.

---

# Part VIII. Operator Sketch

The same claim can be written as an operator/register statement.

Let each base Bridge face `f` support a local causal register space.

For two separated coherent regions, define directed update maps:

`U_ij: H_j(t - tau_ij) -> H_i(t)`

and:

`U_ji: H_i(t - tau_ji) -> H_j(t)`.

In a theory with a true shared present, one might try to identify these as one symmetric relation.

In Causal Coherence, they cannot be identified because their domains and codomains live at different retarded events.

So the oriented register basis per face is:

`{r_f^+, r_f^-}`.

The dimension of the separated update register per face is therefore:

`dim span{r_f^+, r_f^-} = 2`.

Summing over the base screen count:

`N_reg = sum_f 2 = 2 N_single`.

Thus:

`N_reg = 2pi L_c^2 / l_P^2`.

This is the operator form of:

`b = 2pi`.

---

# Part IX. Why This Does Not Double Count `a = 4pi`

The beta proof also uses:

`a = 4pi`.

That factor counts the micro update path time:

`tau_c = 4pi L_c / c`.

It is a temporal cycle/closure factor.

The `b = 2pi` factor counts register multiplicity:

how many oriented Bridge records participate in maintaining the coherent patch.

They are related by the same ontology, but they count different things.

`a` answers:

"How long is the return-closed micro update cycle?"

`b` answers:

"How many oriented causal registers must the coherent patch carry?"

So using both is not double counting.

It is the difference between:

- path closure,
- register multiplicity.

---

# Part X. Why Not `b = pi`

`b = pi` is the one-screen unoriented count:

`N_single = pi L_c^2 / l_P^2`.

It treats a Bridge cell as a passive area tile.

That is insufficient for Causal Coherence because stable relation is not passive occupancy.

Stable relation is maintained retarded update.

An unoriented cell cannot distinguish:

`i receives j_past`

from:

`j receives i_past`.

So `b = pi` undercounts the coherent register requirement.

It corresponds to a weaker branch in which the patch is an area screen but not yet a fully mutual causal coherence register.

---

# Part XI. Why Not `b = 4pi`

`b = 4pi` would require four independent register records per base screen cell.

The orientation lemma only supplies two:

- one ordered direction,
- the reverse ordered direction.

A further doubling would need a distinct physical degree of freedom not already counted by:

- the two directed register orientations in `b`,
- the return-closed update path in `a`.

Without such a new independent register, `b = 4pi` double-counts the temporal return closure already carried by `a = 4pi`.

So the minimal directed coherent-register multiplicity is:

`2`.

Therefore:

`b = 2pi`.

---

# Part XII. Consequence For `beta`

The v4 beta factorization is:

`beta = a b / d`.

The branch assignments are:

`a = 4pi`,

`b = 2pi`,

`d = 2pi`.

Therefore:

`beta = (4pi)(2pi)/(2pi)`.

So:

`beta = 4pi`.

This lemma directly supports the hardest remaining beta proof point.

It does not prove `a = 4pi` or `d = 2pi`; those remain supplied by the v4 horizon/micro-cycle proof package.

---

# Part XIII. What This Lemma Closes

This lemma improves the v4 proof package by showing:

1. the Bridge Constant supplies the base causal cell,
2. the effective screen count supplies `N_single = pi L_c^2 / l_P^2`,
3. Lorentzian retarded orientation supplies the required factor of `2`,
4. the result is `N_dir = 2pi L_c^2 / l_P^2`,
5. therefore `b = 2pi`.

It converts the old wording:

`bidirectional register count is the preferred interpretation`

into the sharper conditional claim:

`bidirectional register count follows if a Bridge cell is an oriented causal-update register`.

---

# Part XIV. Remaining Honest Gap

The proof still depends on the Bridge-register orientation principle.

The next deeper proof target is to derive that principle from an explicit action or operator algebra.

Possible next formal target:

`Bridge Register Action Lemma`

showing that the elementary Bridge contribution is not scalar area occupancy but an oriented causal update term of the form:

`source_past -> receiver_now`.

Until that exists, the correct status is:

`b = 2pi` is conditionally derived from Bridge-as-oriented-causal-register logic.

That is stronger than numerology.

It is not yet a final theorem from `P0` alone.

---

# Part XV. Compact Version

The proof in one chain:

`B` is the primitive Bridge update object.

`cB = l_P^2` is its spatial face.

The effective screen count uses:

`A_c / (4 l_P^2) = pi L_c^2 / l_P^2`.

But a causal update register is directed:

`source_past -> receiver_now`.

Stable coherence requires both directed records:

`i <- j_past`

and:

`j <- i_past`.

Therefore each base Bridge screen cell contributes two oriented causal records:

`N_dir = 2 N_single`.

So:

`N_dir = 2pi L_c^2 / l_P^2`.

Therefore:

`b = 2pi`.

And with:

`a = 4pi`,

`d = 2pi`,

we recover:

`beta = 4pi`.
