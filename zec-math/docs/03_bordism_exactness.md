# 03 — Bordism, Boundaries, and Zero by Exactness

## 1. Why bordism fits the page-flip idea

For a closed oriented manifold \(M\), let \(-M\) denote the same underlying manifold with reversed orientation.

In oriented bordism, disjoint union is addition and orientation reversal is additive inverse:

\[
[M]+[-M]=0.
\]

The cylinder

\[
W=M\times[0,1]
\]

has oriented boundary

\[
\partial W=(-M)\sqcup M
\]

(up to the conventional ordering/sign convention).

Thus

\[
M\sqcup(-M)
\]

is a boundary and therefore represents the zero bordism class.

This gives a rigorous geometric model for the slogan:

\[
\text{universe}+\text{orientation-reversed universe}=0.
\]

## 2. Boundary is stronger than scalar cancellation

Suppose a chain \(R\) satisfies

\[
R=\partial W.
\]

Then automatically

\[
\partial R=\partial^2W=0.
\]

So \(R\) can be highly structured and nonzero as a chain while representing zero homology:

\[
[R]=0.
\]

This motivates a ZEC phrase that is mathematically sharper than “zero contains complexity”:

\[
\boxed{\text{The complete structured totality is exact.}}
\]

Local representatives can be enormous while the global obstruction class vanishes.

## 3. The fifth-dimensional coincidence

If a complete universe history is modeled by a 4-manifold \(M^4\), then the simplest bordism exhibiting

\[
M^4\sqcup(-M^4)\sim0
\]

is 5-dimensional:

\[
W^5=M^4\times[0,1].
\]

This resembles the intuitive “fifth-dimensional page flip.”

However, ZEC should **not** infer that a literal physical fifth dimension exists. In the current model, \(W\) is a mathematical witness of an equivalence relation. Turning it into physical ontology would be an additional hypothesis requiring evidence.

## 4. Decorated bordism

Bare oriented manifolds are not enough to encode physics. A physical history may require decorations such as

\[
U=(M,o,t,g,s,P,A,\Phi,\ldots),
\]

where:

- \(o\): orientation,
- \(t\): time orientation,
- \(g\): Lorentzian or generalized geometry,
- \(s\): spin or pin structure,
- \(P\): gauge bundle,
- \(A\): connection,
- \(\Phi\): matter fields.

The relevant bordism group would then be some decorated/generalized group

\[
\Omega_4^{\mathcal S}
\]

for a yet-to-be-determined physical structure \(\mathcal S\).

The actual research question becomes:

\[
\boxed{
[U_{\rm total}]_{\Omega_4^{\mathcal S}}=0?
}
\]

If not, the candidate totality leaves a topological residual.

## 5. Why ordinary oriented bordism is only a toy

Real cosmological spacetime is not simply a compact closed smooth oriented 4-manifold. It may be noncompact, have singularities or conformal boundaries, carry a Lorentzian causal structure, and include gauge/matter data.

Therefore ordinary \(\Omega_4^{SO}\) should currently be treated as a proof-of-concept algebra, not the final physical object.

Potential future frameworks include:

- bordism with specified boundary/asymptotic conditions,
- spin or pin bordism,
- equivariant bordism under \(\Theta\),
- bordism decorated by gauge bundles,
- causal/Lorentzian cobordism with physically justified restrictions,
- stable homotopy or spectrum-level refinements.

## 6. Relation to the Tate formulation

Bordism supplies a candidate abelian group \(A\). If \(\Theta\) acts on decorated bordism classes, then the norm/difference machinery applies:

\[
N=1+\Theta,
\qquad
D=1-\Theta.
\]

The global obstruction is then

\[
\widehat H^0(C_2,\Omega_4^{\mathcal S})
=
\frac{\ker(1-\Theta)}{\operatorname{im}(1+\Theta)}.
\]

This is one of the most promising concrete targets in the project:

\[
\boxed{
\text{Compute the ZEC Tate obstruction of a physically decorated bordism group.}
}
\]

If that group is nonzero, ZEC produces real selection conditions rather than automatic cancellation.

## 7. Ontic exactness hierarchy

There are several increasingly strong notions:

### Level A — scalar neutrality

\[
Q(R)=0
\]

for one number \(Q\).

### Level B — all chosen additive invariants vanish

\[
I_k(R)=0\quad\forall k.
\]

### Level C — bordism/null-class neutrality

\[
[R]=0\in\Omega_4^{\mathcal S}.
\]

### Level D — involutive norm-exactness

\[
R\in\operatorname{im}(1+\Theta).
\]

### Level E — full obstruction exactness

All relevant Tate/generalized cohomological residuals vanish.

ZEC should ultimately aim for the strongest physically justified level, not merely zero energy.
