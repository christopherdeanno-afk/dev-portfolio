# Page 062

Chunk: `chunk_003_pages_051_075`

Now require the null cone to control signal propagation. For a plane wave

`Phi ~ exp[i(k . x - omega t)]`

the principal symbol gives

`-A omega^2 - C k^2 = 0`

For null propagation we require the characteristic speed to be `c`, so

`omega^2 = c^2 k^2`

Hence

`C = -A c^2`

Choose normalization `A = 1/c^2`. Then

`(1/c^2) partial_t^2 Phi - nabla^2 Phi + mu^2 Phi = 0`

with

`mu^2 = F`

This is exactly

`(Box + mu^2) Phi = 0`

where

`Box = (1/c^2) partial_t^2 - nabla^2`

### Result
The hyperbolic real-time carrier law is forced by the causal cone plus the minimal local symmetry assumptions.

### Note
At this stage `mu` is only a mass-like scale. Its physical interpretation requires the quantum action scale.

---

## Step 8. Envelope Dynamics

### Claim
The low-bandwidth envelope of the causal carrier yields Schrodinger form.

### Extra input
Empirical action scale `hbar`.

### Derivation
Set

`mu = m c / hbar`

so the carrier law becomes

`[(1/c^2) partial_t^2 - nabla^2 + (m^2 c^2 / hbar^2)] Phi = 0`

Introduce the carrier decomposition

`Phi(x,t) = exp(-i omega_c t) Psi(x,t)`

with

`omega_c = m c^2 / hbar`

Compute derivatives:

`partial_t Phi = exp(-i omega_c t) (partial_t Psi - i omega_c Psi)`

`partial_t^2 Phi = exp(-i omega_c t) (partial_t^2 Psi - 2 i omega_c partial_t Psi - omega_c^2 Psi)`

Insert:

`(1/c^2)(partial_t^2 Psi - 2 i omega_c partial_t Psi - omega_c^2 Psi) - nabla^2 Psi + (m^2 c^2 / hbar^2) Psi = 0`

Since

`omega_c^2 / c^2 = m^2 c^2 / hbar^2`

the carrier terms cancel, leaving

`(1/c^2) partial_t^2 Psi - (2 i omega_c / c^2) partial_t Psi - nabla^2 Psi = 0`

Now assume the slow-envelope regime:

`|partial_t^2 Psi| << omega_c |partial_t Psi|`

Then the first term is negligible, so

`-(2 i omega_c / c^2) partial_t Psi - nabla^2 Psi = 0`

Multiply by `-(hbar^2 / 2m)` and use `omega_c = m c^2 / hbar`:

`i hbar partial_t Psi = -(hbar^2 / 2m) nabla^2 Psi`

This is the free Schrodinger equation.

### Continuity
Take the equation and its complex conjugate:

`i hbar partial_t Psi = -(hbar^2 / 2m) nabla^2 Psi`

`-i hbar partial_t Psi* = -(hbar^2 / 2m) nabla^2 Psi*`

Multiply the first by `Psi*`, the second by `Psi`, subtract, and obtain

`partial_t |Psi|^2 + nabla . j = 0`

with

`j = (hbar/m) Im(Psi* nabla Psi)`

### Result
Schrodinger evolution and probability continuity are envelope-level consequences of real-time causal propagation.

---

## Step 9. Gauge-Covariant Phase Transport

### Claim
Electromagnetic coupling appears from local phase covariance of the coherence field.

### Derivation
Take the free envelope law

`i hbar partial_t Psi = -(hbar^2 / 2m) nabla^2 Psi`

Now require invariance under local phase redefinition

`Psi(x,t) -> exp[i q chi(x,t)/hbar] Psi(x,t)`

Ordinary derivatives do not transform covariantly:

`partial_mu Psi -> exp[i q chi/hbar] (partial_mu + i q partial_mu chi / hbar) Psi`

To cancel the extra term, define covariant derivatives

`D_t = partial_t + i q phi / hbar`
