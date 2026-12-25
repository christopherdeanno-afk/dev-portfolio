# 15 — Categorical Duality, Bordism, and Why Dual Is Not the Same as Inverse

Status: **Pass 02 correction of the proposed rigid-category section.**

The categorical language remains useful, but it must not be used to smuggle the ZEC zero relation in as a consequence of duality alone.

## 1. Symmetric monoidal history category

Let \(\mathbf C_{\rm ZEC}\) be a symmetric monoidal category whose objects are admissible spatial/boundary data and whose morphisms are admissible histories/cobordisms.

Take

\[
\otimes\equiv\sqcup,
\qquad
\mathbf 1\equiv\emptyset.
\]

A mirror operation assigns a dual-like object

\[
X^*=\Theta X.
\]

For a dualizable object there are morphisms

\[
\operatorname{coev}_X:
\mathbf1\to X\otimes X^*,
\]

\[
\operatorname{ev}_X:
X^*\otimes X\to\mathbf1,
\]

satisfying the snake identities.

## 2. The crucial correction

Dualizability does **not** imply

\[
X\otimes X^*\cong\mathbf1.
\]

The evaluation and coevaluation maps need not be invertible morphisms.

Therefore the existence of a categorical mirror does not by itself prove

\[
[X]+[\Theta X]=0.
\]

That cancellation requires an additional decategorification/equivalence/group-completion step or a genuinely invertible/Picard object.

## 3. Three different notions that must remain separate

### A. Dual object

\[
X^*=\Theta X.
\]

This supplies evaluation and coevaluation.

### B. Tensor-invertible object

There exists \(Y\) such that

\[
X\otimes Y\cong\mathbf1.
\]

This is strictly stronger.

### C. Zero after bordism/equivalence/group completion

Even when the history is not tensor-invertible as an object, a decategorified invariant may satisfy

\[
[X]+[\Theta X]=0.
\]

For oriented bordism this occurs because the cylinder supplies a bordism witnessing that an oriented manifold plus its orientation reverse bounds.

ZEC is primarily interested in notion C, not in pretending A automatically implies B.

## 4. Correct categorical ZEC architecture

A safer architecture is

\[
\mathbf C_{\rm histories}
\xrightarrow{\Pi}
A_{\rm ontic}
\xrightarrow{\text{Tate}}
\widehat H^\bullet(C_2,A_{\rm ontic}),
\]

where \(\Pi\) is a physically justified decategorification/generalized charge functor.

Then

\[
\Theta:\mathbf C_{\rm histories}\to\mathbf C_{\rm histories}
\]

induces

\[
\Theta:A_{\rm ontic}\to A_{\rm ontic}.
\]

The zero condition is tested **after** this map rather than assumed from duality:

\[
\boxed{
[R]=0\in\widehat H^0(C_2,A_{\rm ontic}).
}
\]

## 5. Why coevaluation is still conceptually useful

The coevaluation picture

\[
\mathbf1\to X\otimes\Theta X
\]

can still serve as a mathematical representation of a paired boundary/history construction.

But ZEC should interpret it as a morphism internal to the structured theory, not as literal temporal creation from a prior nothing.

There need not be an external time ordering

\[
\emptyset\;\text{then}\;X\sqcup\Theta X.
\]

Instead, the morphism may be part of the timeless mathematical data whose decategorified residual is zero.

## 6. Relation to the Tate upgrade

Pass 02 gives a stronger categorical target. If the decategorified structure lifts to a \(C_2\)-spectrum \(X\), the central comparison is the norm

\[
X_{hC_2}\to X^{hC_2}
\]

and the residual is the Tate cofiber

\[
X^{tC_2}.
\]

This is better suited to ZEC than forcing all history objects themselves to be tensor-invertible.

## 7. Research rule

Future categorical work must always label which statement is being made:

- dualizable,
- invertible,
- null-bordant,
- zero in a Grothendieck group,
- norm-exact,
- or Tate-trivial.

These are related but not interchangeable.
