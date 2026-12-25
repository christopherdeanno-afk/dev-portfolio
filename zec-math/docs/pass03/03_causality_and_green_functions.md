# Pass 03.03 — Causality and Retarded/Advanced Green Operators

## 1. Causal order is branch-relative

For a time-oriented Lorentzian branch \(U\), write

\[
C_U^+(p),\qquad C_U^-(p)
\]

for its future and past causal cones, and write \(p\preceq_Uq\) when a
future-directed causal curve in that *branch* runs from \(p\) to \(q\).

The intrinsic time orientation on \(U_-\) is chosen so that the comparison
isometry \(r:U_+\to U_-\) sends plus-future vectors to minus-future vectors.
Consequently,

\[
\boxed{
r(C_{U_+}^+(p))=C_{U_-}^+(r(p)),
\qquad
p\preceq_{U_+}q\Longleftrightarrow r(p)\preceq_{U_-}r(q).
}
\]

Thus the causal posets are order-isomorphic, not physically opposite causal
orders. Relative to a single shared orientation that is retained on both
copies, the same map instead sends future cones to past cones. These are two
descriptions of the same geometry, not competing claims.

## 2. Global hyperbolicity

Global hyperbolicity is invariant under a diffeomorphism/isometry. If
\(\Sigma_+\) is a Cauchy surface of \(U_+\), then \(r(\Sigma_+)\) is a Cauchy
surface of \(U_-\). Hence

\[
\boxed{
U_+\text{ globally hyperbolic}
\Longrightarrow
U_-\text{ globally hyperbolic}.
}
\]

This result is conditional on an actual global isometry. It does not say that
arbitrary cosmological solutions possess a mirror partner.

## 3. Green-operator proposition

Let \(P_+\) and \(P_-\) be a natural normally hyperbolic operator (or a
Green-hyperbolic operator) related by

\[
r^*P_-=P_+r^*.
\]

On globally hyperbolic branches, let \(E_{\rm ret}^\pm\) and
\(E_{\rm adv}^\pm\) denote the unique retarded and advanced Green operators,
defined using the relevant branch's own time orientation. Uniqueness and the
support condition give

\[
\boxed{
r^*E_{\rm ret}^- = E_{\rm ret}^+r^*,
\qquad
r^*E_{\rm adv}^- = E_{\rm adv}^+r^*.
}
\]

**Reason.** The pullback of the target retarded solution solves the plus
equation and has support in the plus future because \(r\) is
future-preserving between the intrinsic branch orientations. Uniqueness of the
retarded Green operator gives the identity.

If the target is instead described with the plus branch's shared orientation,
then its intrinsic future is the shared past. In that representation,

\[
\boxed{
\Theta E_{\rm ret}^{(+)}\Theta^{-1}=E_{\rm adv}^{(+)}.
}
\]

Equivalently, after restoring the mirror branch's own future label,

\[
\boxed{
\Theta E_{\rm ret}^{(+)}\Theta^{-1}=E_{\rm ret}^{(-)}.
}
\]

This is the rigorous content behind “advanced for the shared comparison can be
retarded for the mirror branch.” It is a statement about cone orientation and
Green-operator support, not an appeal to intuition.

## 4. A flat scalar illustration

For the massless wave operator in \(1+1\) Minkowski space, retarded support
from \(x'\) lies in

\[
t-t'\ge |x-x'|,
\]

whereas advanced support lies in

\[
t'-t\ge |x-x'|.
\]

Under \(t\mapsto-t\), the two conditions exchange. If the target branch uses
\(t_-=-t\) as its future-directed time coordinate, the first condition is
again its retarded condition. `code/pass03_classical_checks.py` verifies this
support exchange directly.

## 5. Limitation

This theorem provides local causal consistency only. It does not supply a
global absorber condition, justify a Wheeler--Feynman theory, remove horizons,
or determine cosmological boundary conditions. It also does not make the two
branches operationally communicable.
