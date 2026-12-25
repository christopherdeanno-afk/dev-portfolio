# Pass 03.01 — Einstein--Maxwell Mirror Covariance

## Result

Classical sourceful Einstein--Maxwell theory admits the minimal mirror of
`00_scope_and_conventions.md`. The mirror preserves the local equations and
positive local electromagnetic energy. It reverses directed flux in a shared
time comparison. This is a covariance result; it does not prove global ZEC
norm-exactness.

## 1. Maxwell covariance proposition

**Proposition.** Let \(r:M_+\to M_-\) be the orientation-reversing isometry
of Pass 03.00. If

\[
dF_+=0,
\qquad d(*_+F_+)=\mathcal J_+,
\]

and the minus fields obey

\[
r^*F_-=-F_+,
\qquad r^*\mathcal J_-=\mathcal J_+,
\]

then

\[
dF_-=0,
\qquad d(*_-F_-)=\mathcal J_-.
\]

**Proof.** Pull back the two target equations. The first becomes

\[
r^*(dF_-)=d(r^*F_-)=d(-F_+)=0.
\]

For the second, the orientation lemma gives

\[
r^*(*_-F_-)=-*_+r^*F_-=*_+F_+.
\]

Hence

\[
r^*d(*_-F_-)=d(*_+F_+)=\mathcal J_+=r^*\mathcal J_-.
\]

Since pullback by a diffeomorphism is injective, the target Maxwell equation
follows. \(\square\)

The sign on \(F\) is essential in this convention. Omitting it exchanges the
usual time-reversal parities of electric and magnetic fields and fails to give
the intended source transformation.

## 2. Three-vector check

Use the local decomposition

\[
F=-E_i\,dt\wedge dx^i
+\frac12\epsilon_{ijk}B^k\,dx^i\wedge dx^j.
\]

For \(\tau(t,\mathbf x)=(-t,\mathbf x)\), the field rule
\(F^\Theta=-\tau^*F\) gives

\[
\boxed{
\mathbf E^\Theta(t,\mathbf x)=\mathbf E(-t,\mathbf x),
\qquad
\mathbf B^\Theta(t,\mathbf x)=-\mathbf B(-t,\mathbf x).
}
\]

The corresponding current rule is

\[
\boxed{
\rho^\Theta(t,\mathbf x)=\rho(-t,\mathbf x),
\qquad
\mathbf j^\Theta(t,\mathbf x)=-\mathbf j(-t,\mathbf x).
}
\]

Thus Maxwell's equations retain their usual form. These are active field
transformation statements in a fixed shared chart; a passive coordinate change
has different component language but the same geometric content.

## 3. Stress tensor and local positive energy

The electromagnetic stress tensor is quadratic in \(F\). Naturality of tensor
contraction and \(r^*F_-=-F_+\) yield

\[
\boxed{r^*T_-^{\rm EM}=T_+^{\rm EM}.}
\]

For a unit future timelike vector \(u_+\), let \(u_-:=r_*u_+\), interpreted
using the mirror branch's own future orientation. Then

\[
T_-^{\rm EM}(u_-,u_-)=T_+^{\rm EM}(u_+,u_+).
\]

In an orthonormal shared frame,

\[
u_{\rm EM}=\frac12(\mathbf E^2+\mathbf B^2)\ge0,
\qquad
\mathbf S=\mathbf E\times\mathbf B.
\]

Therefore

\[
\boxed{u_{\rm EM}^\Theta=u_{\rm EM}\circ\tau,\qquad
\mathbf S^\Theta=-\mathbf S\circ\tau.}
\]

In the same frame, tensor pullback gives

\[
T_{00}^\Theta(t,\mathbf x)=T_{00}(-t,\mathbf x),
\]

\[
T_{0i}^\Theta(t,\mathbf x)=-T_{0i}(-t,\mathbf x),
\]

\[
T_{ij}^\Theta(t,\mathbf x)=T_{ij}(-t,\mathbf x).
\]

This is the precise version of “local energy is positive on both sides while
flux reverses.” It does **not** say \(T_{ab}^{(-)}=-T_{ab}^{(+)}\), which
would violate the Einstein equation under a metric pullback.

## 4. Einstein covariance proposition

The Einstein tensor is a natural tensor of the metric. Consequently,

\[
r^*G[g_-]=G[r^*g_-]=G[g_+].
\]

Together with \(r^*g_-=g_+\) and the stress-tensor relation, this proves:

\[
G[g_+]+\Lambda g_+=8\pi G T_+
\quad\Longleftrightarrow\quad
G[g_-]+\Lambda g_-=8\pi G T_-.
\]

The cosmological constant is mirror-even in this classical construction. It
does not cancel as a scalar energy contribution. Whether it leaves an ontic
residual is a separate question about the physical history/equivalence theory.

## 5. Differential-form invariants and first obstruction candidates

The kinetic density and the Pontryagin density have different parity:

\[
r^*(F_-\wedge *_-F_-)=-F_+\wedge *_+F_+,
\]

\[
r^*(F_-\wedge F_-)=F_+\wedge F_+.
\]

Because \(r\) reverses the orientation of integration, the ordinary Maxwell
action is invariant, while the integrated \(F\wedge F\) number changes sign:

\[
\int_{M_-}F_-\wedge *_-F_-=
\int_{M_+}F_+\wedge *_+F_+,
\]

\[
\int_{M_-}F_-\wedge F_-=-
\int_{M_+}F_+\wedge F_+.
\]

Thus a fixed-coefficient \(\theta F\wedge F\) term is an obstruction to the
minimal \(T\)-mirror unless its coefficient transforms appropriately or has a
time-reversal-compatible value. This is pursued in
`07_tate_field_obstructions.md`.

## 6. Scope boundary

The proposition proves only covariance of a pair *once* \(r\) and the mirror
fields are supplied. It does not manufacture a partner branch, identify the
pair with the norm image in \(A_{\rm ontic}\), or show that gravity permits a
smooth mirror surface. Those are independent Pass-03 tests.
