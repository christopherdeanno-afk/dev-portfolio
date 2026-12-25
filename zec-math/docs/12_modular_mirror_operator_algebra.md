# 12 — Tomita–Takesaki Modular Mirror Structure

Status: **Pass 02 — retained, with explicit separation between theorem and ZEC hypothesis.**

This file develops the strongest operator-algebraic connection found so far. The established mathematics is Tomita–Takesaki modular theory. The ZEC-specific move is to interpret the modular commutant/mirror as the algebraic image of the ontic partner branch.

## 1. Standard modular-theory input

Let \(\mathcal A_U\subset B(\mathcal H_\Omega)\) be a von Neumann algebra and let \(|\Omega\rangle\) be cyclic and separating for \(\mathcal A_U\).

Define the densely-defined antilinear Tomita operator

\[
S_0 A|\Omega\rangle=A^\dagger|\Omega\rangle,
\qquad A\in\mathcal A_U.
\]

Its closure has polar decomposition

\[
\boxed{S=J\Delta^{1/2}},
\]

where \(J\) is antiunitary modular conjugation and \(\Delta\) is the positive modular operator.

Tomita–Takesaki theory gives

\[
\boxed{J^2=I},
\]

\[
\boxed{J\mathcal A_UJ=\mathcal A_U'},
\]

\[
\boxed{J\Delta J=\Delta^{-1}},
\]

and

\[
\Delta|\Omega\rangle=|\Omega\rangle.
\]

These statements are standard mathematics and do not depend on ZEC.

## 2. ZEC commutant hypothesis

ZEC may impose the additional identification

\[
\boxed{\mathcal A_{\Theta U}:=\mathcal A_U'.}
\]

This is a hypothesis, not a consequence of Tomita–Takesaki theory. A commutant need not physically be another universe. In AQFT it often encodes observables commuting with a chosen algebra and can be related to causal complements under additional assumptions.

Under the ZEC identification, the modular conjugation implements the observable-level mirror:

\[
\boxed{\Theta_{\rm obs}(A):=JAJ.}
\]

Since \(J^2=I\), applying the mirror twice returns the original observable algebra.

## 3. Relative modular generator

Define

\[
\boxed{K_\Omega:=-\ln\Delta.}
\]

Functional calculus and \(J\Delta J=\Delta^{-1}\) imply

\[
JK_\Omega J
=-J(\ln\Delta)J
=-\ln(\Delta^{-1})
=\ln\Delta
=-K_\Omega.
\]

Hence

\[
\boxed{JK_\Omega J=-K_\Omega.}
\]

Furthermore, since \(\Delta\Omega=\Omega\),

\[
\boxed{K_\Omega|\Omega\rangle=0.}
\]

Thus the distinguished modular state is annihilated by a generator which is odd under the mirror involution.

This is the first operator-algebraic realization found in the project of the ZEC pattern

\[
\text{mirror exchange} \quad + \quad \text{difference generator} \quad + \quad \text{zero total state}.
\]

## 4. Finite bipartite purification model

Take

\[
\mathcal H_\Omega=\mathcal H_U\otimes\mathcal H_{\Theta U}
\]

and a faithful Schmidt state

\[
|\Omega\rangle
=
\sum_i\sqrt{p_i}\,|i\rangle_U\otimes|\tilde i\rangle_{\Theta U},
\qquad p_i>0.
\]

The reduced density matrices are

\[
\rho_U=\sum_i p_i|i\rangle\langle i|,
\qquad
\rho_{\Theta U}=\sum_i p_i|\tilde i\rangle\langle\tilde i|.
\]

For the standard left algebra, the modular operator is

\[
\boxed{\Delta=\rho_U\otimes\rho_{\Theta U}^{-1}.}
\]

Therefore

\[
K_\Omega
=-\ln\Delta
=(-\ln\rho_U)\otimes I
-I\otimes(-\ln\rho_{\Theta U}).
\]

Define the branch modular Hamiltonians

\[
K_U=-\ln\rho_U,
\qquad
K_{\Theta U}=-\ln\rho_{\Theta U}.
\]

Then

\[
\boxed{K_\Omega=K_U-K_{\Theta U}}
\]

with tensor identities understood.

And because every Schmidt-diagonal basis vector \(|i,\tilde i\rangle\) has equal logarithmic weight on the two sides,

\[
\boxed{(K_U-K_{\Theta U})|\Omega\rangle=0.}
\]

This supplies an established mathematical origin for the **difference form** that Pass 01 introduced as a doubled Hamiltonian constraint.

## 5. Modular Hamiltonian is not automatically physical Hamiltonian

One must not identify

\[
K_U\stackrel{?}{=}H_U
\]

without additional physical structure.

For a Gibbs/KMS state of the form

\[
\rho_U=Z^{-1}e^{-\beta H_U},
\]

one has

\[
K_U=-\ln\rho_U=\beta H_U+(\ln Z)I.
\]

If the branches have matched normalization, the constants cancel in the relative generator, yielding

\[
K_\Omega
=\beta(H_U-H_{\Theta U}).
\]

Thus the Pass-01 constraint

\[
H_U-H_{\Theta U}=0
\]

can emerge from the modular relation only under suitable KMS/Gibbs or analogous conditions.

## 6. Opposite modular-time orientations

Use the standard modular flow convention

\[
\sigma_t^U(A)=\Delta^{it}A\Delta^{-it}.
\]

The commutant has inverse modular operator. Therefore

\[
\sigma_t^{\Theta U}(B)=\Delta^{-it}B\Delta^{it}.
\]

For \(B=JAJ\), modular conjugation gives

\[
\boxed{
J\sigma_t^U(A)J
=
\sigma_{-t}^{\Theta U}(JAJ).
}
\]

This is a precise operator-algebraic version of the page-flip intuition:

\[
U:t
\quad\longleftrightarrow\quad
\Theta U:-t.
\]

The identity is mathematical. The interpretation of modular time as physical time requires an additional hypothesis such as the thermal-time proposal.

## 7. Conditional ZEC Modular Mirror Proposition

**Assumptions**

1. \((\mathcal A_U,\Omega)\) is a standard von Neumann algebra/vector pair.
2. ZEC identifies \(\mathcal A_{\Theta U}=\mathcal A_U'\).
3. The ontic mirror on observables is implemented by modular conjugation.

**Then**

\[
\Theta_{\rm obs}^2=I,
\]

\[
\Theta_{\rm obs}(K_\Omega)=-K_\Omega,
\]

\[
K_\Omega\Omega=0,
\]

and modular flow is exchanged with reversed parameter orientation.

This does **not** prove that the commutant is a separate cosmological branch. It says that if ZEC makes that identification, the required involution, zero generator, and opposite flow are already supplied by a mature operator-algebraic theorem.

## 8. Research consequences

The next questions are no longer vague:

- What physical principle would select a standard pair \((\mathcal A_U,\Omega)\) for a whole cosmological branch?
- Can the partner algebra be justified as an ontic complement rather than merely an algebraic commutant?
- Under what conditions is modular flow geometric or physically temporal?
- Can topological/integral ZEC residuals be mapped naturally into modular spectral data?
- Does the zero eigenspace of \(K_\Omega\) carry the same mod-2 information as the Tate fixed-sector obstruction?

The final two questions motivate `docs/14_modular_tate_bridge.md`.
