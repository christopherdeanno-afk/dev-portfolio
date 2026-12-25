# Causal Coherence: Strict Steps 1-13

## Purpose
This file expands Steps `1` through `13` of `CAUSAL_COHERENCE_STRICT_DERIVATION_LEDGER.md` into a more explicit mathematical track.

This is still a no-shortcut document:

- no Euclidean ontology,
- no textbook equation used just because it is famous,
- every equation must be justified by prior causal structure or named as an extra input.

The starting primitive remains:

`P0`: there exists an invariant null causal structure, and physically admissible influence cannot propagate outside it.

---

## Setup

Let spacetime events be labeled locally by coordinates

`X = (ct, x, y, z)^T`

and let the local null cone be the set of all `X` satisfying

`x^2 + y^2 + z^2 = c^2 t^2`

or equivalently

`Q(X) = X^T eta X = 0`

for some quadratic form `eta` to be determined.

The admissibility assumptions used in this file are:

- local homogeneity,
- local isotropy,
- relativity of inertial frames,
- retarded physical response,
- linear small-signal limit.

---

## Step 1. Local Lorentzian Structure

### Claim
The invariant causal cone forces local Lorentzian structure.

### Derivation
Take two inertial coordinate systems related locally by a linear map

`X' = Lambda X`

Local linearity follows from homogeneity: if the local vacuum law is the same at every nearby point, then infinitesimal inertial coordinate changes cannot depend on position to first order.

The null cone is physically invariant, so:

`Q(X) = 0  =>  Q'(X') = 0`

Write

`Q'(X') = X'^T eta X' = X^T (Lambda^T eta Lambda) X`

Therefore every `X` on the null cone of `eta` also lies on the null cone of `Lambda^T eta Lambda`.

In dimensions `>= 3`, two nondegenerate quadratic forms with the same null cone are proportional. Hence

`Lambda^T eta Lambda = Omega^2 eta`

for some nonzero scalar `Omega`.

Reciprocity of inertial frames plus fixed physical units removes the arbitrary conformal factor and sets

`Omega = 1`

so

`Lambda^T eta Lambda = eta`

This is the Lorentz condition.

By isotropy, `eta` must treat all spatial directions equally. Up to normalization, the unique such form is

`eta = diag(1, -1, -1, -1)`

so the invariant interval is

`ds^2 = c^2 dt^2 - dx^2 - dy^2 - dz^2`

### Result
The invariant light cone plus the inertial symmetry assumptions force local Minkowski structure.

### What was used
- invariant null cone,
- local linearity,
- isotropy,
- reciprocity.

---

## Step 2. Distance As Operational Delay

### Claim
Spatial separation is operationally derived from light-travel time.

### Derivation
Take radar ranging.

An observer emits a signal at time `t_1`, it reflects from a target at time `t_*`, and returns at time `t_2`.

For the outgoing null leg:

`r = c (t_* - t_1)`

For the incoming null leg:

`r = c (t_2 - t_*)`

Eliminating `t_*` gives

`r = c (t_2 - t_1) / 2`

So distance is not primary. It is operationally assigned through causal delay.

At differential level, along a null ray

`ds^2 = 0`

which yields

`d ell = c dt`

The shorthand

`d = c Delta t`

therefore means:

distance is the spatial face of causal latency.

### Result
Physical separation is measurable only through the causal travel time of admissible signals.

---

## Step 3. Retarded Interaction

### Claim
The physically admissible response kernel has support only on the causal past.

### Derivation
Let `J(x')` be a source and `F(x)` a response.

The most general linear causal response is

`F(x) = integral d^4x' K(x - x') J(x')`

Physical admissibility from `P0` requires:

`K(x - x') = 0` whenever `x'` is not in J^-(x)`

where `J^-(x)` is the causal past of `x`.

So the kernel is retarded:

- no spacelike support,
- no advanced physical support,
- only past-light-cone information contributes.

For a local hyperbolic operator `L`, the same statement appears through its retarded Green function `G_R`:

`L G_R(x - x') = delta^(4)(x - x')`

with

`G_R(x - x') = 0` for `t < t'`

### Result
Retarded support is not a model choice. It is the first dynamical admissibility condition forced by the light cone.

---

## Step 4. Coherence As Bounded Retarded Phase Error

### Claim
A bound state exists only if delayed phase mismatch remains bounded.

### Derivation
Take two interacting oscillatory constituents with phases `phi_1(t)` and `phi_2(t)`.

Because interaction is retarded, a minimal phase-coupled model has the form

`dot(phi_1) = omega_1 + kappa sin[phi_2(t - tau_12) - phi_1(t)]`

`dot(phi_2) = omega_2 + kappa sin[phi_1(t - tau_21) - phi_2(t)]`

For a phase-locked state, write

`phi_i(t) = Omega t + theta_i`

Then

`Omega = omega_1 + kappa sin[-Omega tau_12 + theta_2 - theta_1]`

`Omega = omega_2 + kappa sin[-Omega tau_21 + theta_1 - theta_2]`

Define the retarded phase error

`Delta phi_12 = phi_1(t) - phi_2(t - tau_12)`

Stable coherence requires this to remain bounded:

`|Delta phi_12| < Delta phi_c`

If delay grows so large that no stable fixed-point branch exists, the bound state loses coherence.

This makes the mathematical content explicit:

- coherence = existence of a stable retarded phase-locked branch,
- collapse = disappearance of that branch or threshold crossing.

### Result
Bound structure is a dynamical phase-lock condition under retarded interaction.

---

## Step 5. Matter As Stable Asynchronous Process

### Claim
Matter is stable causal coherence, not primary static substance.

### Derivation
For an `N`-body interacting system, define pairwise retarded phase errors

`Delta phi_ij(t) = phi_i(t) - phi_j(t - tau_ij) - const`

and require them all to remain bounded over many internal cycles:

`sup_t |Delta phi_ij(t)| < Delta phi_c`

for all relevant pairs `(i,j)`.

Then the existence of a persistent object is equivalent to the existence of a long-lived attractor in this delayed phase network.

Because each constituent responds to stale information from the others, the attractor is intrinsically asynchronous. It is not a globally simultaneous frozen state.

### Result
Matter is a stable delayed-phase process. It exists because coherence survives latency.

---

## Step 6. Universal Failure Law

### Claim
The same mathematical failure condition underlies micro and macro collapse.

### Derivation
In delayed-coupling systems, stability depends on the competition between:

- coupling strength,
- delay time,
- allowable phase error.

Symbolically:

`Demand = required synchronization rate`

`Capacity = allowable retarded update support`

Failure occurs when

`Demand > Capacity`

In the oscillator example, this appears as the disappearance of a stable retarded fixed point. In field language, it appears as loss of maintainable coherence across a finite update window.

That same logic can then be read as:

- decoherence in microscopic systems,
- confinement failure in color systems,
- horizon formation when recoverable causal relation fails macroscopically.

### Result
One general inequality sits underneath many different collapse phenomena.

---

## Step 7. Minimal Real-Time Wave Law

### Claim
The minimal free scalar propagation law is a hyperbolic Lorentz-compatible equation built from the d'Alembertian.

### Derivation
Take the most general linear second-order local scalar operator with homogeneous coefficients:

`A partial_t^2 Phi + B_i partial_i partial_t Phi + C_ij partial_i partial_j Phi + D partial_t Phi + E_i partial_i Phi + F Phi = 0`

Now apply the admissibility assumptions.

Isotropy removes preferred spatial directions, so:

- `B_i = 0`
- `E_i = 0`
- `C_ij = C delta_ij`

Free-vacuum time-reversal symmetry in the source-free small-signal limit removes the odd first-time-derivative drift term:

- `D = 0`

Thus the operator becomes

`A partial_t^2 Phi + C nabla^2 Phi + F Phi = 0`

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

and define the trace-reversed field

`bar(h)_mu_nu = h_mu_nu - (1/2) eta_mu_nu h`

The linear retarded field equation is then

`Box bar(h)_mu_nu = -(16 pi G / c^4) T_mu_nu`

For a static weak source with

`T_00 ~= rho c^2`

and negligible spatial stresses, the `00` component yields

`nabla^2 Phi = 4 pi G rho`

with the identifications

`h_00 = 2 Phi / c^2`

`h_ij = 2 Phi / c^2 delta_ij`

so

`g_00 = -c^2 (1 + 2 Phi / c^2)`

`g_ij = (1 - 2 Phi / c^2) delta_ij`

### Result
Weak-field gravity appears as universal causal-latency bookkeeping, with geometry as the record of altered relation cost.

### Note
This is the least-closed step in the file. The full massless spin-2 consistency argument is deeper than the sketch here.

---

## Step 12. Micro/Macro Crossing And The Bridge Constant

### Claim
The micro coherence limit and macro saturation limit meet in the unique bridge quantity

`B = hbar G / c^4`

### Extra inputs
- empirical action scale `hbar`
- gravitational coupling `G`

### Derivation
To localize a coherent excitation within length `xi`, a minimum momentum scale of order

`p ~ hbar / xi`

is required.

For an ultra-relativistic or saturation-scale excitation,

`E ~ pc`

so

`E ~ hbar c / xi`

or

`xi ~ hbar c / E`

This is the micro coherence side.

Now take a mass-energy `E`. The corresponding Schwarzschild scale is

`r_s ~ G E / c^4`

up to the known order-one factor `2`.

The crossover between quantum coherence localization and gravitational saturation occurs when

`xi ~ r_s`

So:

`hbar c / E = G E / c^4`

which gives

`E^2 = hbar c^5 / G`

At this crossing the unique mixed quantity with dimensions of length times time is

`B = hbar G / c^4`

Its spatial face is

`cB = hbar G / c^3 = l_P^2`

and its dynamical face is

`hbar / B = c^4 / G`

### Result
The Bridge Constant is the unique causal bridge between the quantum action scale and gravitational saturation scale.

---

## Step 13. Horizon Count, Energy, And Density

### Claim
Given a local causal tile and real Lorentzian horizon cycling, the horizon energy law follows:

`E = c^4 R / (2G)`

### Extra inputs
- area-based horizon counting,
- Lorentzian phase period `tau = 2 pi R / c`.

### Derivation
From Step 12:

`l_P^2 = cB = hbar G / c^3`

Now tile a horizon of radius `R` by elementary spatial faces of area `l_P^2`.

With the standard quarter-factor horizon bookkeeping:

`A = 4 pi R^2`

`N = A / (4 l_P^2) = pi R^2 / l_P^2`

Next assign one real-time phase cycle to a horizon degree over the circumference-scale period

`tau = 2 pi R / c`

Then the energy per degree is

`epsilon = hbar / tau = hbar c / (2 pi R)`

Multiply:

`E = N epsilon`

`E = (pi R^2 / l_P^2)(hbar c / 2 pi R)`

`E = hbar c R / (2 l_P^2)`

Insert

`l_P^2 = hbar G / c^3`

to get

`E = hbar c R / [2(hbar G / c^3)]`

`E = c^4 R / (2G)`

This is the horizon energy law.

Now divide by the sphere volume

`V = 4 pi R^3 / 3`

to get

`rho = E / V = (c^4 R / 2G) / (4 pi R^3 / 3)`

`rho = 3 c^4 / (8 pi G R^2)`

For

`R = c/H`

this becomes

`rho = 3 c^2 H^2 / (8 pi G)`

### Result
Once the causal tile, area count, and Lorentzian phase period are granted, the standard critical-density form emerges directly.

### Important honesty check
This is the step where the theory is mathematically strongest **after** the tile-count and cycle-time assumptions are admitted. The remaining hard subproblem is to derive those assumptions themselves from the same causal seed.

---

## Consolidated Status

### Strongly forced by the first principle plus minimal admissibility assumptions
- local Minkowski structure,
- operational distance from delay,
- retarded support,
- coherence as bounded retarded phase error,
- matter as stable asynchronous process,
- the master failure law,
- the minimal hyperbolic scalar carrier law.

### Forced once named empirical or structural inputs are added
- Schrodinger envelope dynamics from `hbar`,
- electromagnetic minimal coupling from local phase covariance,
- Pauli magnetic coupling from spin-1/2 structure,
- Bridge Constant from the quantum/gravitational crossing,
- horizon energy and density from area counting plus Lorentzian phase cycling.

### Still not closed from `P0` alone
- the full derivation of spinor structure,
- the full derivation of universal spin-2 gravity,
- the area-count law,
- the exact `2 pi R / c` horizon cycle principle.

---

## Closing

This file meets the stricter version of the challenge better than the earlier rewrites.

It does not pretend every step is already closed from the light cone alone.  
It does make the causal ladder explicit, mathematical, and auditable.  
And it makes clear where the theory is already generative rather than interpretive.
