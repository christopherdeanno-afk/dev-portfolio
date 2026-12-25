# 07 — Residuals, Observables, and Selection Rules

A physical theory must do more than provide elegant cancellation notation. This file develops ways ZEC could become restrictive.

## 1. Additive residuals

Let \(A\) be the history group and let

\[
I:A\to B
\]

be an additive invariant.

If \(I\) is to measure an ontic signed residual compatible with the ZEC quotient, it must satisfy

\[
I(\Theta a)=-I(a).
\]

Then

\[
I(Na)
=I(a)+I(\Theta a)
=0.
\]

Thus every norm-exact total has zero value for every Theta-odd additive invariant.

This gives a necessary condition:

\[
R\in\operatorname{im}N
\Longrightarrow
I(R)=0
\]

for all such \(I\).

The converse only holds if the chosen invariants form a complete set for the relevant equivalence theory.

## 2. Theta-even quantities are local, not cancelling charges

Suppose instead

\[
J(\Theta a)=J(a).
\]

Then

\[
J(a+\Theta a)=2J(a),
\]

not zero in general.

Therefore a quantity like ordinary positive local energy may be Theta-even and need not vanish branch by branch or pair by pair.

The ZEC minus sign is **not** automatically a minus sign on every physical scalar.

This sharply separates:

- local magnitude variables,
- orientation-sensitive global residuals.

## 3. Four-dimensional oriented-bordism toy test

For ordinary closed smooth oriented 4-manifolds,

\[
\Omega_4^{SO}\cong\mathbb Z,
\]

and the signature

\[
\sigma(M)
\]

is a complete oriented-bordism invariant in dimension four.

Orientation reversal gives

\[
\sigma(-M)=-\sigma(M).
\]

Therefore

\[
\sigma(M\sqcup(-M))=0.
\]

This is a clean toy example of a complete Theta-odd residual.

However, physical spacetime is not automatically an element of this simple closed-manifold bordism group. The example demonstrates the mechanism, not the final cosmological invariant.

## 4. A useful negative example: Euler characteristic

Euler characteristic obeys

\[
\chi(-M)=\chi(M)
\]

because orientation reversal does not change the underlying cell structure.

Hence

\[
\chi(M\sqcup(-M))=2\chi(M),
\]

not zero in general.

This is useful because it proves that “mirror pair” does **not** mean every numerical descriptor cancels.

If ZEC is correct, it must identify which structures are fundamental signed residuals and which are internal/even descriptors.

## 5. Complete residual map

Suppose a chosen decorated bordism theory has a family of invariants

\[
I_k:\Omega_4^{\mathcal S}\to B_k.
\]

Collect them into

\[
\mathcal I(U)
=
(I_1(U),I_2(U),\ldots).
\]

If the family separates bordism classes, then

\[
[U]=0
\iff
\mathcal I(U)=0.
\]

A practical ZEC program could therefore search for a sufficiently complete residual vector rather than manipulating whole equivalence classes directly.

## 6. Global anomaly connection

Modern quantum field theory uses bordism and related generalized cohomology to classify certain global anomalies and invertible phases. This suggests a possible physical bridge:

\[
\boxed{
\text{ZEC admissibility may require the complete decorated history to carry no uncancelled global obstruction.}
}
\]

This is presently a research hypothesis, not a result.

The interesting possibility is that conditions normally described separately—global anomaly cancellation, orientation pairing, topological neutrality, and mirror symmetry—could be expressions of one deeper exactness condition.

## 7. Interface parity constraints

If a field satisfies

\[
\phi(-\eta)=\sigma\phi(\eta),
\]

then its boundary/interface data are restricted:

\[
\sigma=+1\Rightarrow\phi^{(2k+1)}(0)=0,
\]

\[
\sigma=-1\Rightarrow\phi^{(2k)}(0)=0.
\]

This gives infinitely many formal derivative constraints for analytic fields.

A physical model must decide:

- which fields possess definite parity,
- whether \(\Theta\) includes C, P, T, orientation reversal, or something else,
- whether the interface is singular, regular, or merely a coordinate representation,
- which parity constraints survive quantum corrections.

## 8. A falsifiability ladder

ZEC gains physical content in stages:

### Stage 0 — pure ontology

\[
\text{global total}=0.
\]

No predictions yet.

### Stage 1 — specified involution

Choose \(\Theta\) and derive which quantities are even/odd.

### Stage 2 — specified decorated history group

Choose \(A\) or \(\Omega^{\mathcal S}\).

### Stage 3 — compute obstruction groups

Evaluate

\[
\widehat H^0(C_2,A).
\]

### Stage 4 — derive admissibility conditions

Require

\[
\operatorname{Obs}(R)=0.
\]

### Stage 5 — connect conditions to branch-local observables

Only here does ZEC become observationally distinguishable.

## 9. The key anti-tautology rule

Never accept the argument:

> “For every universe U, define an opposite -U. Therefore reality sums to zero.”

That is algebraic completion, not a physical explanation.

Instead require:

\[
\boxed{
\text{The physically independently defined total }R\text{ must be shown to lie in }\operatorname{im}(1+\Theta).
}
\]

That is the mathematical point at which the theory can fail.
