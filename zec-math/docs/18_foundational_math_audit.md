# 18 — Mathematical Audit of the Foundational Narrative

## Scope and verdict

This audit checks the mathematical content of the supplied foundational
narrative. Its elementary arithmetic is correct when its symbols are assigned
their standard meanings, but several claims require qualifications to avoid
turning a useful metaphor into a mathematical or physical conclusion.

The core algebra has been retained in corrected form in
`docs/17_foundational_narrative.md`. Nothing in this audit establishes ZEC as
physics; it distinguishes valid conditional mathematics from interpretation.

## 1. The cancellation equation

The familiar identity

\[
+X+(-X)=0
\]

is correct in an abelian group when \(-X\) denotes the additive inverse of
\(X\). It is then an identity by definition.

That is not automatically the same as a statement about two physical
universes. In the ZEC formalism, a mirror operation is first only an
involution:

\[
\Theta^2=1.
\]

This alone does **not** imply \(\Theta U=-U\). The appropriate general
statement is

\[
N(U)=U+\Theta U,
\qquad
[N(U)]=0\ \text{in}\ A/(1+\Theta)A.
\]

For a mirror-invariant total \(R\), the non-tautological condition is

\[
R\in\operatorname{im}N.
\]

The failure of this condition is measured by

\[
\widehat H^0(C_2,A)
=
\frac{\ker(1-\Theta)}{\operatorname{im}(1+\Theta)}.
\]

This distinction is essential: quotient-zero/norm-exactness is a proposed
ontic condition, whereas literal inverse cancellation is automatic once an
inverse has been declared.

## 2. The norm/difference consistency check

With

\[
N=1+\Theta,
\qquad D=1-\Theta,
\qquad\Theta^2=1,
\]

the existing project equations are correct:

\[
DN=(1-\Theta)(1+\Theta)=1-\Theta^2=0,
\]

\[
ND=(1+\Theta)(1-\Theta)=1-\Theta^2=0.
\]

Hence each norm pair is mirror-invariant, since

\[
D\,N(U)=0.
\]

The converse can fail. A fixed element may have a mod-2 obstruction. For
example, if \(A=\mathbb Z e\) and \(\Theta e=e\), then

\[
\ker D=\mathbb Z e,
\qquad
\operatorname{im}N=2\mathbb Z e,
\qquad
\widehat H^0(C_2,A)\cong\mathbb Z/2.
\]

Thus symmetry alone does not prove cancellation.

## 3. Infinite collections cannot be summed informally

For a finite family,

\[
\sum_{i=1}^{n}N(U_i)
=N\!\left(\sum_{i=1}^{n}U_i\right)
\]

is correct. It is sufficient to say that every finite collection of paired
histories is norm-exact.

For an infinite family, the expression

\[
\sum_{i=1}^{\infty}\bigl(X_i+(-X_i)\bigr)=0
\]

is not automatically defined. An arbitrary abelian group has finite sums but
no notion of an infinite sum. A valid infinite version needs, for example:

- finite support in a direct sum;
- a specified topological completion and convergence of partial sums; or
- a pointwise involution on a family, without attempting to take a total sum.

One must not rearrange a conditionally convergent infinite series merely by
pairing terms. Nor does the algebra imply that there are infinitely many
branches; it permits any chosen indexing family.

“Infinity plus one” and products involving infinity are not ordinary numbers
without a specified framework. If cardinality is intended, one must choose a
cardinal \(\kappa\); for every infinite cardinal,
\(\kappa+1=\kappa\) and \(n\kappa=\kappa\) for each nonzero finite \(n\).
Those cardinal identities say nothing about a convergent physical total.

## 4. A wave picture needs extra structure

A drawn wave can have positive and negative excursions while a chosen average
or integral is zero, but that conclusion requires a domain, measure, and
integrability. The relevant mathematical statement would be

\[
\int_S f\,d\mu=0,
\]

not merely that \(f\) has both signs. This integral condition is different
from either literal group cancellation or zero in the ZEC quotient. Without
an ambient domain, the wave is only an analogy, as the narrative itself
intends.

## 5. Sign reversal is not negative local energy

The replacement

\[
U\longmapsto\Theta U
\]

may reverse an ontic orientation or an additive residual, but it does not
prove

\[
E(\Theta U)=-E(U).
\]

Both branches may have positive energy under their own local dynamics. Any
globally signed energy, action, charge, or measure must be defined and shown
to be \(\Theta\)-odd. General relativity also makes a universal total-energy
claim delicate, particularly for cosmological spacetimes.

## 6. Two time arrows: the toy calculation is sound but conditional

The branch reparametrization used in `docs/06_toy_cosmology.md` is
algebraically correct. If

\[
a(\eta)=a_0+b\eta^2,
\qquad t_+=\eta\ (\eta>0),
\qquad t_-=-\eta\ (\eta<0),
\]

then both branch-local derivatives are positive:

\[
\frac{da}{dt_+}=2bt_+,
\qquad
\frac{da}{dt_-}=2bt_-.
\]

It establishes a possible parametrized toy symmetry, not a second universe,
a physical Big-Bang matching condition, or an arrow of thermodynamic time.
Those require a dynamical model, a physical clock, state/boundary conditions,
and a defined action of \(\Theta\).

## 7. What does not follow from “no prior rule”

The statements “absolute nothing has no law forbidding an excitation” and
“therefore an excitation may occur” are not deductions in standard logic.
The absence of a stated prohibition does not supply:

\[
\text{a state space},\quad
\text{a possibility relation},\quad
\text{a dynamics},\quad
\text{or an existence theorem}.
\]

Similarly, treating the meta-level assertion “nothing is the case” as a
property internal to literal nothing creates a category error unless a formal
metaphysical semantics is supplied. These claims can motivate a model, but the
mathematics neither proves self-instability of nothingness nor derives an
initial excitation.

## 8. Corrected claim ledger

| Claim | Mathematical status |
| --- | --- |
| \(X+(-X)=0\) | Correct identity if \(-X\) is the additive inverse. |
| \([U+\Theta U]=0\) in \(A/(1+\Theta)A\) | Correct by definition of the quotient. |
| A mirror-invariant total is paired | Conditional; requires vanishing of its Tate obstruction. |
| A pair has zero total physical energy | Not implied; define a \(\Theta\)-odd energy first. |
| Arbitrarily many pairs sum to zero | Correct only for finite sums or a specified infinite-sum structure. |
| “No law forbids it” produces an excitation | Not a mathematical inference. |
| Opposite time orientations give two forward local times | Correct in the stated toy reparametrization; not yet physical cosmology. |
| There are infinitely many universes with different laws | Speculative hypothesis, not a consequence of the algebra. |

## 9. Result

The narrative's usable mathematical core is sound after this replacement:

\[
\boxed{
\text{nontrivial local representatives}
\quad\text{with}\quad
\text{zero mirror-equivariant residual}
}
\]

Its stronger metaphysical and cosmological claims remain open hypotheses. The
next legitimate mathematical step is still the project’s existing one: find a
physically justified \(C_2\)-object \(X_{\rm phys}\), define its mirror
action, and compute whether the relevant Tate residual vanishes.
