# 14 — Modular Spectral Pairing and a Candidate Bridge to the Tate Residual

Status: **Pass 02 — new derived toy theorem plus an explicit open bridge problem.**

This file asks whether the \(\mathbb Z_2\)-type residual forced by integral Tate theory has an operator-algebraic shadow in the modular generator.

No identification is assumed. The purpose is to derive what each side independently says and then state exactly what map would be required to connect them.

## 1. Modular oddness

From Tomita–Takesaki theory,

\[
K_\Omega=-\ln\Delta
\]

obeys

\[
\boxed{JK_\Omega J=-K_\Omega}
\]

for antiunitary involution \(J\).

This has an immediate spectral consequence.

## 2. Spectral-pairing proposition

Let \(K\) be self-adjoint and \(J\) antiunitary with

\[
J^2=I,
\qquad
JKJ=-K.
\]

If

\[
K|\psi\rangle=\kappa|\psi\rangle,
\]

then

\[
KJ|\psi\rangle
=-JK|\psi\rangle
=-\kappa J|\psi\rangle.
\]

Therefore every nonzero eigenvalue is mirrored:

\[
\boxed{\kappa\leftrightarrow-\kappa.}
\]

More generally, spectral projections satisfy

\[
\boxed{JE_K(B)J=E_K(-B)}
\]

for Borel sets \(B\).

Hence any spectral asymmetry can only be supported at the fixed point of sign reversal:

\[
\boxed{\kappa=0.}
\]

This is strikingly parallel to Pass 01, where two-element \(\Theta\)-orbits cancel automatically and only fixed orbits can leave a \(\mathbb Z_2\) obstruction.

## 3. Finite-dimensional real form

For an antiunitary involution \(J^2=I\), one can choose a \(J\)-real orthonormal basis in which \(J\) acts as complex conjugation.

In that basis

\[
JKJ=-K
\]

becomes

\[
\overline K=-K.
\]

Since \(K\) is Hermitian,

\[
K^\dagger=K.
\]

Write

\[
K=iA.
\]

Then \(A\) is real, and Hermiticity gives

\[
A^T=-A.
\]

Therefore

\[
\boxed{K=iA\quad\text{with }A\text{ real antisymmetric}.}
\]

A real antisymmetric matrix has even rank. Consequently

\[
\dim\ker K
=
\dim\ker A
\equiv
\dim\mathcal H
\pmod2.
\]

Nonzero eigenvalues can move, collide, and gap while preserving the symmetry, but they do so in \(\pm\kappa\) pairs.

This motivates the finite-dimensional parity

\[
\boxed{
\nu_{\rm mod}(K):=\dim\ker K\pmod2.
}
\]

For a fixed finite-dimensional \(J\)-real space, this parity is invariant under continuous symmetry-preserving deformations.

## 4. Relation to known real/skew index phenomena

Parity-valued indices for real skew-adjoint/Fredholm problems are established mathematical objects. The literature includes \(\mathbb Z_2\)-valued spectral flow and kernel-parity indices under Real symmetry assumptions.

ZEC should not claim invention of mod-2 Fredholm indices.

The interesting question is narrower:

> Does the particular Tomita modular operator selected by a ZEC state carry a Real/Fredholm parity invariant that is the image of the ontic Tate obstruction?

That has not been established.

## 5. The parallel

Integral Tate side:

\[
\Theta\text{-paired nonfixed sectors}
\quad\Rightarrow\quad
\text{no }\widehat H^0\text{ residual},
\]

while fixed sectors can yield

\[
\mathbb Z_2.
\]

Modular spectral side:

\[
\pm\kappa\text{ nonzero spectral pairs}
\quad\Rightarrow\quad
\text{no spectral asymmetry},
\]

while the fixed spectral point

\[
\kappa=0
\]

can support an unpaired parity.

Structurally:

\[
\boxed{
\text{Tate fixed orbit}
\longleftrightarrow
\text{modular zero mode}
}
\]

is an attractive analogy, but not yet a theorem connecting the two theories.

## 6. What a genuine bridge would require

We need a functor or natural assignment

\[
\mathfrak F:
\text{ZEC ontic data}
\longrightarrow
\text{Real modular/Fredholm data}
\]

such that:

1. \(\mathfrak F(\Theta U)\) implements the \(J\)-mirror of \(\mathfrak F(U)\);
2. norm pairs map to spectrally trivial pairs;
3. the assignment is additive under the relevant composition law;
4. homotopic/equivalent ontic histories map to the same index class;
5. fixed ontic residuals map to symmetry-protected zero-mode parity.

If those conditions hold, there could be an induced homomorphism

\[
\boxed{
\chi_{\rm mod}:
\widehat H^0(C_2,A_{\rm ontic})
\longrightarrow
\mathbb Z_2.
}
\]

A nonzero value would mean the ontic parity obstruction has an operator-side witness.

## 7. Stronger spectrum-level version

Pass 02 upgraded the ontic residual to a Tate spectrum

\[
\mathbb T_{\rm ZEC}(X)=X^{tC_2}.
\]

The ideal long-term bridge would therefore not merely map one cohomology group to \(\mathbb Z_2\). It would relate a suitable Real index theory of modular operators to the Tate construction itself.

Schematically:

\[
X^{tC_2}
\longrightarrow
KO/KR\text{-index data of }K_\Omega.
\]

This is a research target, not a present result.

## 8. Important caveats

- The modular generator of a general von Neumann algebra need not have discrete spectrum.
- \(K_\Omega\) need not be Fredholm.
- Its zero eigenspace can be large or continuous-spectrum issues may replace simple kernel counting.
- The cyclic/separating vector \(\Omega\) already lies at modular eigenvalue zero.
- A mod-2 kernel parity is therefore only immediately meaningful in controlled finite-dimensional or Fredholm toy models.

These limitations are reasons to investigate the bridge carefully, not reasons to identify the two \(\mathbb Z_2\)'s by analogy.

## 9. Result of this pass

The useful new theorem is simply:

\[
\boxed{
JKJ=-K
\Rightarrow
\text{nonzero modular spectrum occurs in }\pm\text{ pairs.}
}
\]

In finite \(J\)-real dimension,

\[
\boxed{
K=iA,\quad A^T=-A,
}
\]

so the only unpaired spectral information is zero-mode parity.

That is sufficiently close to the Tate fixed-sector structure to justify a dedicated bridge problem in the research program.
