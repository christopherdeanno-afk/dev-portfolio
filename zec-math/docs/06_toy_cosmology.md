# 06 — Toy Cosmology: Mirror Expansion Without External Time

This file begins the transition from abstract algebra to cosmological variables. It is intentionally a toy model, not a claimed solution of Einstein's equations for the real universe.

## 1. A signed auxiliary parameter

Let \(\eta\in\mathbb R\) be a mathematical parameter used to display both branches at once. It is not assumed to be a physically existing external time.

Define branch-local times by

\[
t_+=\eta\quad(\eta>0),
\qquad
t_-=-\eta\quad(\eta<0).
\]

Thus in either branch

\[
t_\pm\ge 0
\]

measures duration away from the mirror interface.

## 2. Even physical scale factor

Let the physical scale factor be mirror-even:

\[
a(-\eta)=a(\eta).
\]

Take a simple outward-growing form

\[
a(\eta)=a_0+b\eta^2,
\qquad b>0.
\]

Then

\[
\frac{da}{d\eta}=2b\eta.
\]

For the plus branch,

\[
\frac{da}{dt_+}=2bt_+>0.
\]

For the minus branch, because \(t_-=-\eta\),

\[
\frac{da}{dt_-}
=
\frac{da}{d\eta}\frac{d\eta}{dt_-}
=(-2bt_-)(-1)
=2bt_->0.
\]

Both branches are expanding with respect to their own local time even though their \(\eta\)-derivatives have opposite signs.

The corresponding auxiliary Hubble-like quantity

\[
\mathcal H_\eta=\frac{1}{a}\frac{da}{d\eta}
\]

is odd:

\[
\mathcal H_\eta(-\eta)=-\mathcal H_\eta(\eta).
\]

But branch-local Hubble rates are both positive:

\[
H_+=\frac1a\frac{da}{dt_+}>0,
\qquad
H_-=\frac1a\frac{da}{dt_-}>0.
\]

This explicitly realizes the statement:

> opposite global orientation does not imply that one civilization experiences contraction or backward time.

## 3. Big-bang-like zero scale factor

If one insists on

\[
a(0)=0
\]

and also requires \(a\) to be nonnegative and analytic as a function of \(\eta\), mirror-evenness forces its leading nonzero term to have even order:

\[
a(\eta)\sim c\eta^{2k}.
\]

That is already a nontrivial restriction and may not match familiar early-universe scalings.

There is another mathematical option: introduce a **signed tetrad/scale variable** \(b(\eta)\) with

\[
b(-\eta)=-b(\eta),
\]

while the metric depends on \(b^2\). Then the physical spatial scale may be

\[
a=|b|
\]

or the metric factor may depend directly on \(b^2\). This allows an odd crossing through zero while the geometry constructed from the square remains mirror-even.

Time-symmetric/CPT cosmologies already explore related ideas, so this cannot be claimed as a unique ZEC prediction. The ZEC-specific task is to derive the parity choice from ontic exactness rather than assume it.

## 4. Matter field parity

Let a scalar field satisfy

\[
\phi(-\eta)=\sigma\phi(\eta),
\qquad\sigma=\pm1.
\]

If the local equations depend on \(\phi\), \((d\phi/dt)^2\), and a mirror-compatible potential \(V(\phi)\), then both branches can have equal local energy density:

\[
\rho_-(t_-)=\rho_+(t_+)
\]

under the appropriate mirror map.

For an even field,

\[
\phi'(0)=0.
\]

For an odd field,

\[
\phi(0)=0.
\]

These conditions reduce free initial data at the mirror interface.

## 5. Friedmann symmetry check

For a flat FRW-like equation

\[
H^2=\frac{8\pi G}{3}\rho,
\]

the square makes the equation insensitive to the sign of an auxiliary Hubble orientation. If

\[
\rho(-\eta)=\rho(\eta)
\]

and

\[
\mathcal H_\eta(-\eta)=-\mathcal H_\eta(\eta),
\]

then the two sides satisfy the same squared expansion equation.

This is mathematically consistent with opposite \(\eta\)-orientation and identical branch-local physics.

## 6. Canonical GR caution

General relativity already has a Hamiltonian constraint. In minisuperspace one often writes a branch constraint schematically as

\[
\mathcal H(a,p_a,\phi,p_\phi)=0.
\]

Therefore simply doubling GR and writing

\[
\mathcal H_+-\mathcal H_-=0
\]

adds nothing if each term vanishes separately.

A serious ZEC cosmology must instead do one of the following:

1. deparametrize each branch using an internal clock and then relate the reduced Hamiltonians;
2. construct a single global constrained system whose reduced branch descriptions inherit opposite relational time;
3. impose nontrivial global matching/topological conditions not already contained in Einstein's local constraints.

This is a key open problem rather than something to hide.

## 7. First deparametrized sketch

Suppose an internal clock variable \(T\) has conjugate momentum \(P_T\) and a branch admits a constraint of the form

\[
P_T+H_{\rm phys}(q,p)=0.
\]

For the mirror pair, consider

\[
C_{\rm pair}
=
\big(P_{T+}+H_+(q_+,p_+)\big)
-
\big(P_{T-}+H_-(q_-,p_-)\big).
\]

With mirror matching

\[
H_-=H_+\circ\Theta^{-1},
\]

the global constraint is odd under branch exchange. Gauge fixing

\[
T_+=\lambda,
\qquad
T_-=-\lambda
\]

then yields the two local forward-time descriptions.

This is still schematic, but unlike simply subtracting two already-zero GR constraints, it points toward a relational-time construction that can carry physical content.
