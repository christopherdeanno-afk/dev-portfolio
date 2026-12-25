# Page 049

Chunk: `chunk_002_pages_026_050`

This is not introduced as Euclidean machinery. It is the minimal real-time causal wave equation for a massive scalar carrier.

### 2. Rest clock
A massive excitation has an internal carrier frequency:

`omega_c = m c^2 / hbar`

Write the field as a rapidly oscillating carrier times a slowly varying envelope:

`Phi(x,t) = exp(-i omega_c t) Psi(x,t)`

### 3. Slow-envelope limit
Insert the carrier decomposition into the real-time hyperbolic equation. After canceling the rest-frequency terms and dropping the small second envelope time derivative in the low-velocity regime, the envelope law becomes:

`i hbar partial_t Psi = -(hbar^2 / 2m) nabla^2 Psi`

So the Schrodinger equation is not primary. It is the slow-envelope limit of retarded Minkowski propagation.

### 4. Continuity
Define

`rho = |Psi|^2`

`j = (hbar/m) Im(Psi* nabla Psi)`

Then:

`partial_t rho + nabla . j = 0`

Probability continuity is therefore causal coherence conservation.

### 5. External fields as phase-rate modulators
If a scalar potential changes local phase advance rate, then:

`partial_t -> partial_t + i V / hbar`

If phase-lock must remain gauge-covariant under electromagnetic transport, then minimal coupling is forced:

`nabla -> nabla - i q A / hbar`

`partial_t -> partial_t + i q phi / hbar`

This yields:

`i hbar partial_t Psi = [(-i hbar nabla - q A)^2 / 2m + q phi] Psi`

So gauge-covariant Schrodinger dynamics emerges as causal phase transport under finite latency.

### 6. Relativistic correction
If the next time-derivative term is retained, the envelope keeps a finite-bandwidth correction:

`i hbar partial_t Psi = -(hbar^2 / 2m) nabla^2 Psi + (hbar^2 / 2m c^2) partial_t^2 Psi`

For stationary states this reproduces the leading `p^4` relativistic correction.

---

## Part VIII. Electron Interaction With A Magnetic Field

### 1. Why a magnetic field matters
If the electron is a spinful causal carrier, then its internal phase cannot ignore a background electromagnetic channel. A magnetic field shifts the allowed phase-lock rate between the spin carrier and the external field.

### 2. Spinful causal law
For a spin-1/2 carrier, the minimal first-order Lorentz-covariant retarded law is the Dirac equation in real time.

Reducing the retarded Dirac carrier to a low-energy two-component envelope yields the Pauli form:

`i hbar partial_t Psi = [(pi^2 / 2m) + q phi - (q hbar / 2m) sigma . B + ...] Psi`

where `pi = -i hbar nabla - q A`.

### 3. Zeeman term
The magnetic interaction term

`-(q hbar / 2m) sigma . B`

is not added by hand as magic. It is the phase-lock energy shift of a spinful carrier in a background magnetic update channel.

Equivalently, the Larmor rate is:

`omega_L = g mu_B B / hbar`

and the energy shift is:

`Delta E = m_j hbar omega_L = m_j g mu_B B`

So the electron interacts with a magnetic field because the field changes the local phase-advance rule for the spin carrier.

---

## Part IX. The Macro Limit: Gravity And Black Holes
