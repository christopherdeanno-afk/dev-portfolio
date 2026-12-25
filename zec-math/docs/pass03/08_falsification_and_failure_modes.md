# Pass 03.08 — Falsification and Failure Modes

## Purpose

This file records ways the proposed field-theory extension can fail. Passing a
classical covariance calculation is not confirmation of ZEC.

## 1. Results that survived this pass

| Claim | Status | Basis |
| --- | --- | --- |
| Classical Einstein--Maxwell equations admit the minimal mirror | proved from stated geometric assumptions | `01_einstein_maxwell_mirror.md` |
| Local EM energy can remain positive while flux reverses | proved from field parity | `01_einstein_maxwell_mirror.md` |
| Intrinsic retarded propagation remains retarded | proved conditional on global hyperbolicity and natural operator covariance | `03_causality_and_green_functions.md` |
| \(K_{ij}\) is mirror-odd | proved from the stated ADM convention | `02_adm_and_mirror_surface.md` |
| A smooth fixed reflection surface has \(K_{ij}=0\) | proved | `02_adm_and_mirror_surface.md` |
| Global de Sitter gives a smooth toy realization | checked analytically and symbolically | `05_cosmological_and_junction_toys.md` |

## 2. Failures or restrictions found

| Candidate claim | Pass-03 result |
| --- | --- |
| Every expanding cosmology has a smooth central mirror surface | false; a fixed smooth surface requires time-symmetric Cauchy data, and flat expanding de Sitter slicing fails it. |
| A pair action equal to zero produces field equations | false if the mirror relation is imposed before variation; the action becomes identically zero. |
| \(T_{ab}^{(-)}=-T_{ab}^{(+)}\) is required | false; it is incompatible with the metric-pullback Einstein covariance used here. |
| Classical \(T\) is a universal ZEC symmetry | unsupported and likely false microscopically because of known T violation. |
| Maxwell/GR covariance implies norm-exactness | false; a physical history carrier and non-tautological residual map are still absent. |
| Modular and Tate \(\mathbb Z_2\) structures are identified | false; no natural map was constructed. |

## 3. Concrete falsifiers for the minimal mirror model

The following would rule out a proposed *T-only, smooth-surface* realization:

1. Required boundary/Cauchy data are not invariant under the mirror parity
   conditions.
2. The relevant theory contains a fixed \(T\)-odd term, such as a generic
   \(\theta F\wedge F\) coupling, with no compensating parameter
   transformation.
3. The physical configuration has an unmatchable asymptotic, horizon, bundle,
   or junction charge.
4. A distributional Israel stress tensor is required at the supposed
   zero surface but is physically unacceptable.
5. The microscopic theory cannot be equipped with a suitable antiunitary
   CPT/Real extension.
6. A physically justified integral/equivariant coefficient theory has a
   necessary nonzero Tate residual for the actual total history.

Any of these is a failure of that realization, not a reason to redefine the
residual away.

## 4. What is not yet empirically testable

The \(K=0\) surface condition is a selection rule only if ZEC independently
requires a literal smooth mirror surface. At present it is a conditional
geometric result, not an observable prediction. Likewise, the theta-term
restriction is a condition on a T-only implementation, not a measured ZEC
prediction.

The strongest missing link remains:

\[
\text{physical field-history object}
\longrightarrow
\text{integral equivariant residual theory}.
\]

Without it, the theory has valuable no-go tests but no non-tautological
experimental selection rule.

## 5. Recommended falsification target

The next calculation should select a restricted but physical configuration
category: globally hyperbolic spin Lorentzian four-manifolds with a \(U(1)\)
bundle, specified boundary data, and a chosen CPT/Real mirror. One should then
ask whether its integral bundle/boundary/anomaly data define a nonzero fixed
Tate class. A mandatory nonzero class would falsify strong ZEC for that
category.
