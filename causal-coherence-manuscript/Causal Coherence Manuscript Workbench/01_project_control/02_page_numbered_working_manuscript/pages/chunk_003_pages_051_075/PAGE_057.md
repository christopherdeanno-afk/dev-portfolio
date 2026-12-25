# Page 057

Chunk: `chunk_003_pages_051_075`

### Derivation
Because admissible propagation must respect the Lorentzian null structure, the local operator must distinguish time and space with opposite sign.

The minimal second-order scalar operator with that property is the d'Alembertian:

`Box = (1/c^2) partial_t^2 - nabla^2`

So the minimal free scalar law is of the form

`(Box + mu^2) Phi = 0`

for some mass-like scale `mu`.

This is not imported because "Klein-Gordon is famous." It is chosen because:

- it is Lorentz-compatible,
- hyperbolic,
- local,
- second-order,
- and respects the causal cone.

### Hidden assumptions check
- Assumes locality at this stage rather than nonlocal kernel form.
- Assumes second-order minimality.
- The mass-like scale is not yet interpreted.

### Status
Provisionally accepted as the minimal scalar carrier law.

---

## Ledger Step 8: Envelope Dynamics

### Inputs
- Step 7
- empirical action scale `hbar`

### Claim
The low-bandwidth envelope of a real-time causal carrier yields Schrodinger form.

### Derivation
Introduce the empirical quantum action scale `hbar` and define a carrier frequency

`omega_c = m c^2 / hbar`

Write

`Phi(x,t) = exp(-i omega_c t) Psi(x,t)`

Insert into

`[(1/c^2) partial_t^2 - nabla^2 + (m^2 c^2 / hbar^2)] Phi = 0`

and cancel the carrier terms. In the slow-envelope regime, where

`|partial_t^2 Psi| << omega_c |partial_t Psi|`

the envelope obeys

`i hbar partial_t Psi = -(hbar^2 / 2m) nabla^2 Psi`

Therefore Schrodinger form is the low-bandwidth envelope law of a retarded Minkowski carrier.

### Hidden assumptions check
- `hbar` enters here as the empirical action scale.
- A mass parameter is introduced here as carrier scale.
- Slow-envelope approximation is an extra regime assumption.

### Status
Accepted as a derivation of Schrodinger form from the causal carrier law, once `hbar` and the carrier mass scale are admitted.

---

## Ledger Step 9: Gauge-Covariant Phase Transport

### Inputs
- Step 8
- local phase covariance requirement

### Claim
Electromagnetic coupling appears as phase-rate modulation and transport covariance.

### Derivation
If the envelope phase is the physically meaningful coherence variable, then local rephasing symmetry requires derivative replacement under transport:

`partial_t -> partial_t + i q phi / hbar`

`nabla -> nabla - i q A / hbar`

This yields

`i hbar partial_t Psi = [(-i hbar nabla - q A)^2 / 2m + q phi] Psi`

So gauge-covariant Schrodinger form is forced by causal phase transport under local rephasing freedom.

### Hidden assumptions check
- Local phase covariance is an added symmetry assumption.
- This is still low-energy envelope dynamics.

### Status
Accepted as the route to electromagnetic coupling.

---

## Ledger Step 10: Spin And Magnetic Coupling

### Inputs
- Step 1
- Step 3
- Step 9
- empirical spin-1/2 carrier structure

### Claim
A spinful retarded carrier reduced to low energy yields Pauli magnetic coupling.

### Derivation
For a spin-1/2 carrier, the minimal first-order Lorentz-compatible law is the Dirac form in real time. Reducing its retarded carrier envelope in the low-energy limit yields the Pauli term

`-(q hbar / 2m) sigma . B`
