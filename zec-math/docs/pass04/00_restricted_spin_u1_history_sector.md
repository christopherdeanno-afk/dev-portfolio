# Pass 04.00 — Restricted Spin/​U(1) Lorentzian History Sector

## Status

This is the first Pass-04 attempt to attach an **integral physical residual
functor** to the Pass-03 Einstein--Maxwell mirror. It is deliberately narrow.
It does not claim that the selected cohomology group is the full ZEC history
group or spectrum.

## 1. Background category

Consider globally hyperbolic, time-symmetric Lorentzian backgrounds

\[
M=\mathbb R\times\Sigma,
\qquad
g=-dt^2+h_t,
\qquad
h_{-t}=h_t,
\]

equipped with:

- a spin structure;
- a principal \(U(1)\)-bundle \(P\to M\) with connection;
- the minimal Pass-03 mirror \(r(t,x)=(-t,x)\).

The background mirror is an orientation/time-reflecting isometry. On the
gauge bundle it acts by dual pullback:

\[
\Theta_{\rm cl}(P)= (r^{-1})^*(P^*).
\]

Consequently its action on the first Chern class is

\[
\boxed{
\Theta_{\rm flux}(c_1(P))=-r^*c_1(P).
}
\]

Because \(M\) deformation retracts to a Cauchy surface \(\Sigma\),

\[
H^2(M;\mathbb Z)\cong H^2(\Sigma;\mathbb Z).
\]

## 2. Candidate residual functor, not a full ontology

Define the integral flux target

\[
A_{\rm flux}(M):=H^2(M;\mathbb Z).
\]

The first Chern class is additive under tensor product of line bundles,

\[
c_1(P\otimes Q)=c_1(P)+c_1(Q),
\]

and equivariant under the mirror above. Thus it supplies an additive,
\(C_2\)-equivariant **necessary residual map** on this restricted gauge
sector.

It is not yet the group completion of complete cosmological histories. The
correct logical use is one-way:

\[
R\in\operatorname{im}(1+\Theta_{\rm ontic})
\Longrightarrow
\Phi_{\rm flux}(R)\in
\operatorname{im}(1+\Theta_{\rm flux}).
\]

Therefore a nonzero Tate class of \(\Phi_{\rm flux}(R)\) rules out
norm-exactness of \(R\), provided the full physical residual map
\(\Phi_{\rm flux}\) is indeed defined and equivariant.

## 3. Why torsion is essential

The curvature form only detects the real image of \(c_1\). A torsion Chern
class can be represented by a flat connection,

\[
F=0,
\qquad
c_1(P)\ne0\in H^2(M;\mathbb Z)_{\rm tors}.
\]

Such a sector has zero local Maxwell stress tensor, so it survives the
Pass-03 positive-energy discussion untouched. It is nonetheless globally
nontrivial: charged matter can detect its holonomy. This is exactly the kind
of integral/discrete information that is invisible after real or complex
linearization and is therefore compatible with the Pass-02 2-primary result.

## 4. Concrete physical toy background

Use the spatial antipodal quotient of global de Sitter:

\[
M=\mathbb R\times\mathbb{RP}^3,
\qquad
ds^2=-dt^2+H^{-2}\cosh^2(Ht)\,d\Omega^2_{\mathbb{RP}^3}.
\]

The antipodal action on \(S^3\) is free and orientation preserving, so this
is a smooth locally de Sitter, globally hyperbolic quotient with compact Cauchy
surface \(\mathbb{RP}^3\). Since \(\mathbb{RP}^3\cong SO(3)\) is a Lie group,
it is parallelizable; hence \(M\) is spin.

The ordinary local Einstein equation with \(\Lambda=3H^2\) is unchanged by a
flat electromagnetic bundle because \(F=0\) gives \(T_{ab}^{\rm EM}=0\).
This makes the torsion calculation a genuine Einstein--Maxwell topological
sector, not merely an abstract cohomology example.

## 5. Scope boundary

The use of tensor product to make Chern classes additive is a residual-sector
construction. It does not prove that tensoring two gauge bundles is the
physical composition law for complete universes. The result below is therefore
a conditional **necessary obstruction** to ZEC norm-exactness, not a sufficient
definition of ontic zero.
