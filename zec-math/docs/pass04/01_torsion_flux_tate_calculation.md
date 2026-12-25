# Pass 04.01 — A Physical ​\(\mathbb Z_2\) Flux Tate Obstruction

## Result

The restricted spin Einstein--Maxwell sector on
\(\mathbb R\times\mathbb{RP}^3\) has a nontrivial flat \(U(1)\) bundle whose
integral Chern class is a self-mirror, non-norm-exact \(\mathbb Z_2\) Tate
class. This is the first concrete candidate physical obstruction found in the
workspace.

It is conditional on using integral first-Chern-class data as an equivariant
residual functor. It is not yet a full ZEC falsification or a full physical
Tate spectrum.

## 1. Cohomology of \(\mathbb{RP}^3\)

The standard CW decomposition has one cell in each dimension \(0,1,2,3\).
Its cellular boundary maps are

\[
\partial_3=0,
\qquad
\partial_2=2,
\qquad
\partial_1=0.
\]

The cochain differential into degree two is therefore multiplication by two,
and the next differential is zero. Hence

\[
\boxed{H^2(\mathbb{RP}^3;\mathbb Z)\cong\mathbb Z/2.}
\]

Let \(x\) denote its nonzero class. Since the time reflection acts trivially
on the spatial factor,

\[
\Theta_{\rm flux}x=-r^*x=-x=x,
\]

where the final equality uses \(2x=0\).

Thus the induced mirror action on this flux group is the trivial action,
despite being defined geometrically by orientation/time reflection plus bundle
duality.

## 2. Flat bundle realization

The nontrivial character

\[
\pi_1(\mathbb{RP}^3)=\mathbb Z_2
\longrightarrow U(1),
\qquad
1\longmapsto-1,
\]

defines a flat line bundle. Its Chern class is \(x\).

One direct check uses the coefficient sequence

\[
0\to\mathbb Z\to\mathbb R\to\mathbb R/\mathbb Z\to0.
\]

For \(\mathbb{RP}^3\), both \(H^1(-;\mathbb R)\) and
\(H^2(-;\mathbb R)\) vanish, so the Bockstein map identifies

\[
H^1(\mathbb{RP}^3;\mathbb R/\mathbb Z)
\cong
H^2(\mathbb{RP}^3;\mathbb Z)
\cong\mathbb Z_2.
\]

The nontrivial holonomy character therefore has nonzero torsion Chern class,
even though its curvature and local Maxwell stress tensor vanish.

The dual bundle has class \(-x=x\), so the flat sector is genuinely
self-mirror under the Pass-04 mirror operation.

## 3. Tate computation

Let

\[
A_{\rm flux}=\mathbb Z/2\langle x\rangle,
\qquad
\Theta_{\rm flux}=1.
\]

Then

\[
N=1+\Theta=2=0,
\qquad
D=1-\Theta=0.
\]

Therefore

\[
\boxed{
\widehat H^0(C_2,A_{\rm flux})
=\frac{\ker D}{\operatorname{im}N}
=\frac{\mathbb Z/2}{0}
\cong\mathbb Z/2.
}
\]

The class \(x\) is mirror invariant but is not a norm:

\[
x\in\ker(1-\Theta),
\qquad
x\notin\operatorname{im}(1+\Theta).
\]

The companion group is also

\[
\widehat H^{-1}(C_2,A_{\rm flux})\cong\mathbb Z/2.
\]

## 4. Comparison with a free flux sector

For a Cauchy surface \(\Sigma=S^2\times S^1\),

\[
H^2(\Sigma;\mathbb Z)\cong\mathbb Z.
\]

The same time-reflection/dual-bundle rule acts as \(\Theta=-1\). Hence

\[
\widehat H^0(C_2,\mathbb Z_{\rm sign})=0,
\qquad
\widehat H^{-1}(C_2,\mathbb Z_{\rm sign})\cong\mathbb Z/2.
\]

So an ordinary free magnetic-flux lattice does **not** give the desired
degree-zero fixed residual. The torsion, self-dual bundle sector does. This is
why Pass 02's focus on integral/2-primary information was necessary.

## 5. Conditional ZEC consequence

Assume a physical history residual map

\[
\Phi_{\rm flux}:A_{\rm hist}\longrightarrow A_{\rm flux}
\]

is additive and equivariant. If a complete history \(R\) carries the single
nontrivial flat \(\mathbb Z_2\) bundle sector,

\[
\Phi_{\rm flux}(R)=x,
\]

then

\[
\operatorname{Obs}_{\rm flux}(R)=[x]\ne0.
\]

Consequently,

\[
\boxed{R\notin\operatorname{im}(1+\Theta_{\rm hist}).}
\]

This is a genuine conditional selection rule: strong ZEC excludes such a
single unpaired torsion gauge sector, requires a richer mechanism that changes
the residual map, or fails for this physical category.

## 6. What remains unresolved

- The full history composition law has not been defined.
- Pure Maxwell theory with no charged matter cannot locally detect the flat
  holonomy; coupling to charged matter or a quantum observable algebra is
  needed to establish physical observability.
- The minimal classical mirror is not yet the correct CPT/Real quantum action.
- The calculation is a Tate calculation on a residual functor, not the Tate
  spectrum of a full Einstein--Maxwell theory.

These limitations are essential. They keep the result from becoming another
tautological cancellation claim.
