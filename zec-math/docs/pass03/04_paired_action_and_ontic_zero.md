# Pass 03.04 — Paired Action Is Not Ontic Zero

## 1. Ordinary branch action

For a compact region with appropriate boundary data, use schematically

\[
S_U[g,A]
=\frac{1}{16\pi G}\int_M(R-2\Lambda)\,\mathrm{vol}_g
+S_{\rm GHY}
-\frac12\int_MF\wedge*F
-\int_M A\wedge\mathcal J.
\]

The exact Gibbons--Hawking--York sign depends on the signature and on whether a
boundary normal is timelike or spacelike. Its role is to make the metric
variation well posed with the chosen induced boundary metric. No doubled ZEC
sign is hidden in that standard boundary term.

## 2. Mirror transformation of the action

Under the minimal mirror,

\[
r^*\mathrm{vol}_{g_-}=-\mathrm{vol}_{g_+},
\qquad
r^*(F_-\wedge *_-F_-)=-F_+\wedge *_+F_+,
\]

and, modulo a gauge-boundary term,

\[
r^*(A_-\wedge\mathcal J_-)=-A_+\wedge\mathcal J_+.
\]

Pullback by an orientation-reversing map also changes the sign of integration
of a top form. The two signs cancel. With matched boundaries and the correctly
transformed normal/induced orientation, the conclusion is

\[
\boxed{S_{U_-}[g_-,A_-]=S_{U_+}[g_+,A_+].}
\]

The right conclusion is equality of ordinary branch actions, not a claim that
the mirror branch has a negative physical action or negative local energy.

## 3. Why variation must precede mirror restriction

On an *unconstrained* doubled field space, define

\[
S_{\rm pair}[g_+,A_+;g_-,A_-]=S_{U_+}[g_+,A_+]-S_{U_-}[g_-,A_-].
\]

Independent variation gives the standard equations on each branch:

\[
\delta S_{\rm pair}=0
\quad\Longrightarrow\quad
\delta S_{U_+}=0,
\qquad
\delta S_{U_-}=0.
\]

Only **afterwards** may one restrict to the mirror-related subspace. There,
the action difference vanishes,

\[
S_{\rm pair}|_{\rm mirror}=0,
\]

but this is an identity on the restricted configuration space. If it is
imposed before variation, it produces no Euler--Lagrange equations. This
recovers and proves the Pass-01 rule:

\[
\boxed{\text{local variation precedes any global cancellation statement}.}
\]

## 4. Implication ledger

The following statements must remain distinct:

\[
S_{\rm pair}=0,
\qquad
H_+-H_-=0,
\qquad
[R]=0\in\widehat H^0(C_2,A),
\qquad
X^{tC_2}\simeq0.
\]

The first is one scalar action identity. The second is a constrained dynamical
statement and, in GR, may be redundant if both Hamiltonian constraints vanish
separately. The third is elementwise norm-exactness in a specified integral
history module. The fourth is a much stronger spectrum-level condition.

The only general implication presently available is conditional:

\[
X^{tC_2}\simeq0
\Longrightarrow
\pi_n(X^{tC_2})=0\ \text{for all }n.
\]

For \(X=HA\), this yields the vanishing of the corresponding classical Tate
groups. No converse is established, and no arrow from a vanishing classical
action to a Tate or ontic condition exists.

## 5. Boundary limitation

The equality of branch actions assumes that boundaries are paired by \(r\),
that boundary data are transformed consistently, and that all gauge boundary
terms are accounted for. Asymptotic charges, horizons, null boundaries, and
unmatched conformal boundaries may invalidate the simple pairing. They are
therefore candidate ZEC obstructions rather than details to be discarded.
