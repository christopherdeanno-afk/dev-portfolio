# Pass 03.00 — Scope, Geometric Data, and Conventions

## Status

This file fixes the conventions for the first classical field-theory test of
ZEC. Every Pass-03 sign statement refers to these conventions. The resulting
mirror is a **minimal classical time-reflection model**, not a derivation of
CPT, a model of the Standard Model, or a proof of ontic norm-exactness.

We use signature \((-+++ )\), units \(c=\epsilon_0=\mu_0=1\), and a
four-dimensional oriented Lorentzian manifold. Constants can be restored in
the usual way.

## 1. A decorated Einstein--Maxwell branch

A classical branch is the datum

\[
U=(M,g,\mathfrak o,\mathfrak o_t,P,A,\mathcal J),
\]

where:

- \((M,g)\) is a smooth Lorentzian four-manifold;
- \(\mathfrak o\) is a spacetime orientation and \(\mathfrak o_t\) is a
  time orientation;
- \(P\to M\) is a principal \(U(1)\)-bundle;
- \(A\) is a connection, locally represented by a one-form, with curvature
  \(F=dA\) in a local trivialization;
- \(\mathcal J\in\Omega^3(M)\) is the electromagnetic current form.

The field equations are

\[
dF=0,
\qquad d(*F)=\mathcal J,
\]

\[
G_{ab}+\Lambda g_{ab}=8\pi G\,T_{ab}^{\rm EM},
\]

with

\[
T_{ab}^{\rm EM}
=F_{ac}F_b{}^c-\frac14g_{ab}F_{cd}F^{cd}.
\]

The Hodge star is determined by \(g\) **and** \(\mathfrak o\). This is why
orientation cannot be omitted from a Maxwell mirror calculation.

## 2. The comparison map and the branch future

Let

\[
r:M_+\longrightarrow M_-
\]

be an isometry satisfying

\[
r^*g_-=g_+.
\]

For the shared bookkeeping comparison, require that \(r\) reverse both the
chosen common time orientation and the spacetime orientation. A local model is

\[
\tau:(t,x^1,x^2,x^3)\longmapsto(-t,x^1,x^2,x^3).
\]

It has determinant \(-1\), preserves the spatial coordinate orientation, and
reverses the common future cone. The mirror branch is then assigned its own
future orientation so that the image of a future-directed vector in \(U_+\)
is future-directed in \(U_-\). Thus the map is time-reversing in the shared
comparison but order-preserving between the two *intrinsically* time-oriented
branches.

This is the precise non-meta-temporal content of the notation

\[
t_-=-t_+
\]

in a common bookkeeping coordinate. No physical time external to either
branch is introduced.

## 3. Definition: minimal classical ZEC mirror

The Pass-03 classical mirror \(\Theta_{\rm cl}\) maps a plus configuration to
a minus configuration satisfying

\[
r^*F_-=-F_+,
\qquad
r^*\mathcal J_-=\mathcal J_+.
\]

For a globally nontrivial electromagnetic bundle, the first relation means

\[
P_-\simeq (r^{-1})^*(P_+^*),
\qquad
r^*c_1(P_-)=-c_1(P_+).
\]

Locally one may write

\[
A_-=-(r^{-1})^*A_++d\chi.
\]

The dual bundle in this definition is not an assertion that all local energy
or every electric charge is negative. It records the sign reversal of the
curvature required by the conventional classical time-reversal parity
\(\mathbf B\mapsto-\mathbf B\). The electric current three-form has the
different transformation above, giving charge density even and spatial current
odd in a common coordinate system.

Applying the branch exchange twice returns the original fields up to the
canonical double-dual/gauge identification. This provides a genuine classical
\(C_2\) action on gauge-equivalence classes; it is not yet an action on the
unknown ZEC history group \(A_{\rm ontic}\).

## 4. Orientation lemma for the Hodge star

If \(r\) is an orientation-reversing isometry, then for every differential
form \(\alpha\),

\[
\boxed{r^*(*_-\alpha)=-*_+r^*\alpha.}
\]

The minus sign is independent of the degree of \(\alpha\): reversing the
orientation reverses the volume form in the defining identity for the Hodge
star. It is the source of several signs below.

## 5. Transformation ledger

The following table uses the shared orientation/comparison convention. A
statement involving components is therefore not an invariant assertion unless
the comparison frame has also been specified.

| Object | \(\Theta_{\rm cl}\) relation | Parity in \((t,\mathbf x)\mapsto(-t,\mathbf x)\) |
| --- | --- | --- |
| metric \(g\) | \(r^*g_-=g_+\) | even/pullback |
| volume form | \(r^*\mathrm{vol}_-=-\mathrm{vol}_+\) | odd |
| Hodge star | \(r^**_-=-*_+r^*\) | orientation-sensitive |
| potential \(A\) | \(r^*A_-=-A_++d\chi\) | \(A_0\) even, \(A_i\) odd |
| curvature \(F\) | \(r^*F_-=-F_+\) | \(\mathbf E\) even, \(\mathbf B\) odd |
| current 3-form \(\mathcal J\) | \(r^*\mathcal J_-=\mathcal J_+\) | \(\rho\) even, \(\mathbf j\) odd |
| stress tensor | \(r^*T_-^{\rm EM}=T_+^{\rm EM}\) | \(T_{00},T_{ij}\) even; \(T_{0i}\) odd |
| local energy density | \(\rho_-=\rho_+\circ r^{-1}\) | even, nonnegative |
| Poynting vector | \(\mathbf S_-=-\mathbf S_+\) in shared frame | odd |
| ADM metric/lapse | \(h_{ij},N\) pull back evenly | even |
| ADM shift, \(K_{ij}\), \(\pi^{ij}\) | pull back with a minus sign | odd |
| causal future | shared future maps to shared past | relabelled as mirror future |
| retarded Green operator | shared retarded maps to advanced | intrinsic retarded maps to intrinsic retarded |

The Maxwell, Einstein, ADM, and causal entries are proved or qualified in the
following Pass-03 files.

## 6. What this convention does not decide

This definition deliberately does **not** settle:

1. whether the physical ZEC involution is \(T\), \(CPT\), or a Real
   refinement of either;
2. whether two branches meet at a physical hypersurface;
3. whether a pair is norm-exact in the physical history group;
4. whether a commutant is an anti-universe;
5. whether a quantum anomaly allows the mirror.

Those are tests, not definitions. In particular, a theory with observed local
\(T\)-violation cannot be declared invariant under this minimal classical
mirror merely by changing notation.
