# Page 063

Chunk: `chunk_003_pages_051_075`

`D = nabla - i q A / hbar`

with gauge transformations

`phi -> phi - partial_t chi`

`A -> A + nabla chi`

Then

`D_t Psi -> exp[i q chi/hbar] D_t Psi`

`D Psi -> exp[i q chi/hbar] D Psi`

and the free envelope law becomes

`i hbar D_t Psi = [1/(2m)] (-i hbar D)^2 Psi`

or

`i hbar partial_t Psi = [(-i hbar nabla - q A)^2 / (2m) + q phi] Psi`

### Result
Minimal electromagnetic coupling is forced by local phase covariance of the causal coherence amplitude.

---

## Step 10. Spin And Magnetic Coupling

### Claim
A spinful retarded carrier reduced to low energy yields the Pauli magnetic term.

### Extra input
Empirical fact of spin-1/2 carrier structure.

### Derivation
Take the real-time Dirac equation with minimal coupling:

`i hbar partial_t Psi_D = [c alpha . pi + beta m c^2 + q phi] Psi_D`

where

`pi = -i hbar nabla - q A`

Split the four-spinor into large and small components:

`Psi_D = (varphi, chi)^T`

Then

`(i hbar partial_t - q phi - m c^2) varphi = c sigma . pi chi`

`(i hbar partial_t - q phi + m c^2) chi = c sigma . pi varphi`

In the low-energy limit, the lower component is small, so to leading order:

`chi ~= (sigma . pi / 2mc) varphi`

Insert back into the upper equation:

`(i hbar partial_t - q phi - m c^2) varphi = (1/2m) (sigma . pi)(sigma . pi) varphi`

Use the Pauli identity

`(sigma . a)(sigma . b) = a . b + i sigma . (a x b)`

and the commutator

`[pi_i, pi_j] = -i q hbar epsilon_ijk B_k`

to obtain

`(sigma . pi)^2 = pi^2 - q hbar sigma . B`

Hence

`(i hbar partial_t - q phi - m c^2) varphi = [1/(2m)] (pi^2 - q hbar sigma . B) varphi`

Drop the rest energy by factoring out `exp(-i m c^2 t / hbar)` and rename the upper component `Psi`. Then

`i hbar partial_t Psi = [pi^2/(2m) + q phi - (q hbar / 2m) sigma . B] Psi`

### Result
The Pauli magnetic term is the low-energy consequence of a spinful causal carrier.

### Interpretation
The magnetic field changes the allowed local spin phase-lock rate, which appears as the Zeeman interaction energy.

---

## Step 11. Gravity As Universal Causal Bookkeeping

### Claim
Universal modification of causal accessibility by energy leads, in the weak field, to gravitational metric response.

### Extra input
Universality: all forms of energy modify causal relation in the same way.

### Derivation sketch
If every clock, rod, light ray, and matter carrier obeys the same causal admissibility law, then the response to energy cannot depend on particle species.

The weak long-range mediator of a universal Lorentz-compatible interaction cannot be scalar or vector without violating the observed universality pattern for time dilation and light deflection. The consistent infrared structure is massless spin-2.

Write the weak-field metric as

`g_mu_nu = eta_mu_nu + h_mu_nu`
