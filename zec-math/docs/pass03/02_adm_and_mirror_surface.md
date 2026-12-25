# Pass 03.02 — ADM Parity and Mirror-Surface Conditions

## 1. Convention

Let a spacetime be foliated by spacelike hypersurfaces \(\Sigma_t\), with

\[
ds^2=-N^2dt^2+h_{ij}(dx^i+N^i dt)(dx^j+N^j dt).
\]

Use

\[
K_{ij}=
\frac{1}{2N}
\left(\partial_t h_{ij}-D_iN_j-D_jN_i\right),
\]

and

\[
\pi^{ij}=
\frac{\sqrt h}{16\pi G}(K^{ij}-Kh^{ij}).
\]

Changing the convention for \(K_{ij}\) changes several displayed signs
simultaneously but none of the even/odd conclusions.

## 2. ADM mirror lemma

For the shared reflection \(\tau(t,x)=(-t,x)\), define

\[
h_{ij}^\Theta(t,x)=h_{ij}(-t,x),
\qquad
N^\Theta(t,x)=N(-t,x),
\]

\[
(N^i)^\Theta(t,x)=-N^i(-t,x).
\]

Direct substitution into the definition of \(K\) gives

\[
\boxed{K_{ij}^\Theta(t,x)=-K_{ij}(-t,x),}
\]

and hence

\[
\boxed{(\pi^{ij})^\Theta(t,x)=-\pi^{ij}(-t,x).}
\]

The reversal of the shift is required; treating only \(\partial_t\) as odd
while leaving \(N^i\) unchanged is a sign error in a general slicing.

## 3. Constraint check

With the convention above, the Einstein Hamiltonian and momentum constraints
are

\[
{}^{(3)}R+K^2-K_{ij}K^{ij}=16\pi G\,\rho+2\Lambda,
\]

\[
D_j(K^{ij}-h^{ij}K)=8\pi G\,j^i,
\]

where

\[
\rho=T_{ab}n^an^b,
\qquad
j_i=-h_i{}^a n^bT_{ab}.
\]

Under the mirror,

\[
\rho^\Theta(t,x)=\rho(-t,x),
\qquad
(j^i)^\Theta(t,x)=-j^i(-t,x).
\]

Therefore the Hamiltonian constraint is even term by term, while both sides
of the momentum constraint are odd. The constraints are preserved. This
supplies the ADM version of the Einstein--Maxwell covariance result.

For Maxwell data, the same conclusion follows from the shared-frame parities
\(\mathbf E\) even and \(\mathbf B\) odd: energy density is even and the
Poynting/momentum density is odd.

## 4. Fixed mirror hypersurface

Suppose \(\tau\) is a smooth isometric involution with a spacelike fixed set
\(\Sigma\), and suppose its action reverses the normal direction. At a fixed
point,

\[
K_{ij}=K_{ij}^\Theta=-K_{ij},
\]

so

\[
\boxed{K_{ij}|_\Sigma=0.}
\]

Thus a smooth, fixed, time-reflection surface is totally geodesic. This is a
necessary condition, not a generic property of cosmological solutions.

It is also not sufficient by itself for a reflection-symmetric solution. The
complete Cauchy data must be invariant: at minimum the momentum density and
all mirror-odd field data vanish on \(\Sigma\), while mirror-even fields have
vanishing normal derivative there. Subject to a well-posed Einstein--matter
Cauchy problem and compatible data, uniqueness then supplies the local
reflected solution.

## 5. Junction warning

The statement \(K^+_{ij}=-K^-_{ij}\) is ambiguous until normals are fixed.

- For a smooth joined manifold, choose one continuous normal through
  \(\Sigma\). The first and second fundamental forms must agree across the
  surface; a reflection-fixed surface then has \(K=0\).
- If each side uses its *outward* normal, the two normals are opposite. Their
  extrinsic curvatures differ by a sign even for a smooth gluing. That sign is
  not evidence of a thin shell.
- A nonzero jump in \(K_{ij}\) measured with the Israel convention using a
  single specified normal produces surface stress-energy,

\[
S_{ij}=-\frac{1}{8\pi G}\bigl([K_{ij}]-h_{ij}[K]\bigr).
\]

Therefore ZEC cannot infer a nonsingular “zero surface” from opposite
extrinsic curvatures alone. A generic expanding FLRW branch with \(K\ne0\)
cannot be glued to an exact reflected copy across a fixed smooth hypersurface
without additional structure. Disconnected branches or a non-geometric
relation remain valid alternatives.

## 6. Consequence for prior ZEC dynamics

The ADM calculation supports the Pass-01 statement that two branches can have
opposite bookkeeping orientation without negative local energy. It also
sharpens the prior caveat: the classical GR Hamiltonian constraint is already
zero on each physical branch, so a doubled difference constraint contributes
new content only after deparametrization, relational-clock choice, or a
separate global matching condition.
