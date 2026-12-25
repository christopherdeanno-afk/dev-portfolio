# Pass 03.05 — Cosmological and Junction Toy Models

## 1. A smooth mirror-compatible example: global de Sitter

Take the closed FLRW metric

\[
ds^2=-d\eta^2+a(\eta)^2d\Omega_3^2,
\qquad
a(\eta)=H^{-1}\cosh(H\eta),
\qquad
\Lambda=3H^2.
\]

This is global de Sitter space. It is invariant under \(\eta\mapsto-\eta\),
and

\[
a'(0)=0,
\qquad
\mathcal H_\eta=\frac{a'}a=H\tanh(H\eta),
\qquad
\mathcal H_\eta(-\eta)=-\mathcal H_\eta(\eta).
\]

The \(\eta=0\) slice has

\[
K_{ij}=0,
\]

and is therefore a smooth fixed mirror hypersurface. Let the plus branch use
\(t_+=\eta\ge0\), while the minus branch uses \(t_-=-\eta\ge0\) on the
other side. Both see

\[
a(t_\pm)=H^{-1}\cosh(Ht_\pm)
\]

and both expand away from the central minimum.

The ADM constraint is satisfied explicitly. Since

\[
{}^{(3)}R=\frac6{a^2},
\qquad
K_{ij}K^{ij}=3\mathcal H_\eta^2,
\qquad
K^2=9\mathcal H_\eta^2,
\]

we have

\[
{}^{(3)}R+K^2-K_{ij}K^{ij}
=6H^2\bigl(\operatorname{sech}^2(H\eta)+\tanh^2(H\eta)\bigr)
=6H^2=2\Lambda.
\]

This is a valid **classical time-symmetric bounce**, not a Big-Bang creation
model. The scale factor never vanishes.

## 2. A useful failure: flat expanding de Sitter slicing

The flat slicing

\[
ds^2=-dt^2+e^{2Ht}d\mathbf x^2
\]

is an equally valid de Sitter solution, but its constant-\(t\) slices have
nonzero extrinsic curvature. Reflecting one expanding half across a fixed
\(t=0\) surface gives a cusp in the first derivative of the metric unless
additional matching data are supplied. It is not a smooth reflection-fixed
mirror surface.

This counterexample matters: ZEC cannot require every expanding solution to
possess a literal zero hypersurface. The permitted alternatives are a special
time-symmetric solution, a distributional junction with surface stress,
disconnected branches, or no geometric surface at all.

## 3. Electromagnetic propagation toy

On Minkowski space, a plane wave travelling in the \(+z\) direction has

\[
\mathbf E=E_0\cos(kz-\omega t)\,\hat x,
\qquad
\mathbf B=E_0\cos(kz-\omega t)\,\hat y.
\]

The Pass-03 mirror yields

\[
\mathbf E^\Theta=E_0\cos(kz+\omega t)\,\hat x,
\qquad
\mathbf B^\Theta=-E_0\cos(kz+\omega t)\,\hat y.
\]

Its shared-frame Poynting vector points in the \(-z\) direction, while the
branch-local time orientation is reversed. Thus this is a concrete field
example of flux reversal without negative energy. It is not a claim that the
wave is observable from both branches.

## 4. Junction conclusion

For a fixed, smooth, reflection-symmetric surface, the global de Sitter toy
realizes the desired \(K=0\) condition. The flat slicing toy fails it. This
is the first nontrivial Pass-03 selection rule:

\[
\boxed{
\text{a literal smooth ZEC mirror surface restricts allowed Cauchy data to
time-symmetric data.}
}
\]

It is a geometrical condition, not yet a Tate obstruction or an observational
prediction.
