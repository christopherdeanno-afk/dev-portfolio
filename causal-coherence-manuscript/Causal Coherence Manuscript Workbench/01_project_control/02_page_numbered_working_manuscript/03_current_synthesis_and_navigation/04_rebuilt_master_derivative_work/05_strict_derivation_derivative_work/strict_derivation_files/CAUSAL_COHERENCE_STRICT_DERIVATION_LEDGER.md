# Causal Coherence: Strict Derivation Ledger

## Purpose
This file exists to meet the harder challenge exactly:

Do not start from Klein-Gordon.  
Do not start from Dirac.  
Do not start from Friedmann.  
Do not start from Schwarzschild.  
Do not start from Planck area.  
Do not start from QCD as finished formalism.  

Start from one thing only:

The physically real invariant light cone.

Everything else must either:

1. follow from that first principle plus explicitly named admissibility assumptions, or
2. be marked as a later empirical scale input rather than a derived form.

This is the anti-shortcut file.

---

## The Challenge

The challenge is not to "retell" the theory.

The challenge is:

- begin with causal admissibility,
- preserve the real Lorentzian arrow of time,
- derive the allowed mathematical structure,
- and refuse to smuggle in finished textbook equations unless they are forced by prior steps.

If the theory is real in the way claimed, then the structure should grow out of the causal seed by itself.

---

## Rule Set

### Rule 1
Only real Lorentzian causal structure is physically primary.

### Rule 2
The invariant update limit is `c`.

### Rule 3
All separated interaction is retarded.

### Rule 4
No physical mechanism may rely on Euclideanized time as ontology.

### Rule 5
Each derivation step must list:

- inputs,
- claim,
- derivation,
- hidden assumptions check,
- status.

### Rule 6
When a constant enters, label whether it is:

- a structural invariant,
- a conversion constant,
- or an empirical scale input.

---

## Primitive

### `P0`
There exists an invariant null causal structure such that physically admissible influence cannot propagate outside that cone.

Equivalently:

- the light cone is real,
- `c` is invariant,
- causal accessibility partitions spacetime events,
- no interaction can outrun the null boundary.

This is the only true starting primitive.

---

## Minimal Admissibility Assumptions

These are not imported equations. They are the weakest symmetry and consistency assumptions needed to turn `P0` into mathematics.

### `A1` Local homogeneity
No spacetime point is intrinsically preferred for the local form of the admissible law.

### `A2` Local isotropy
No spatial direction is intrinsically preferred in the local vacuum law.

### `A3` Relativity principle
The admissible form of the law is the same for all inertial observers.

### `A4` Real-time orientation
Physical response is retarded rather than advanced in ontology.

### `A5` Linear small-signal limit
In the infinitesimal-response limit, the admissible law may be linearized.

These assumptions are the minimum scaffolding for a local derivation.

---

## Ledger Step 1: Local Lorentzian Structure

### Inputs
- `P0`
- `A1`
- `A2`
- `A3`

### Claim
The invariant causal cone forces local Lorentzian/Minkowski structure.

### Derivation
If the null cone is invariant for all inertial observers, then the transformation between inertial frames must preserve the null set

`x^2 + y^2 + z^2 = c^2 t^2`

up to an overall nonzero factor.

Homogeneity implies the transformation is linear locally.

Isotropy forbids anisotropic preferred spatial coefficients in the local vacuum law.

Relativity forbids a preferred inertial frame.

Therefore the unique quadratic form compatible with invariant null structure is

`ds^2 = c^2 dt^2 - dx^2 - dy^2 - dz^2`

up to overall normalization.

That normalization is fixed by choosing the invariant null speed to be `c`.

### Hidden assumptions check
- Assumes local linearity from homogeneity.
- Assumes differentiable inertial coordinate transformations.
- Does not yet derive global curvature or matter coupling.

### Status
Accepted as the first mathematical consequence of the causal primitive.

---

## Ledger Step 2: Distance Is Operational Delay

### Inputs
- Step 1
- `P0`

### Claim
Spatial separation is not primitive; it is operationally inferred from causal delay.

### Derivation
Because no physically meaningful comparison can occur outside causal contact, separated events cannot be assigned physical relation except through signal exchange.

For an infinitesimal null interval:

`ds^2 = 0`

which gives

`d ell = c dt`

For operational spatial inference, distance is therefore read through causal travel time.

In compressed form:

`d = c Delta t`

Strictly, radar distance uses half the round-trip time, but the theory's conceptual point is the same:

distance is the spatial face of causal latency.

### Hidden assumptions check
- Uses operational measurement logic.
- Compresses radar construction into the shorthand `d = c Delta t`.

### Status
Accepted as a foundational interpretive definition forced by the causal primitive.

---

## Ledger Step 3: Retarded Interaction

### Inputs
- `P0`
- Step 1
- `A4`
- `A5`

### Claim
The admissible response kernel for physical interaction has retarded support.

### Derivation
If no physical influence can escape the light cone, then the response at event `x` to a source at event `x'` must vanish whenever `x'` is not in the causal past of `x`.

So for any admissible response kernel `K_R`:

`K_R(x - x') = 0` unless `x'` lies in `J^-(x)`

Equivalently:

- no spacelike support,
- no advanced ontological support,
- only past-light-cone contribution is physically real.

This is the general retarded interaction principle before any specific field equation is chosen.

### Hidden assumptions check
- This does not yet specify the differential operator.
- It specifies support, not full dynamics.

### Status
Accepted as the first dynamical admissibility condition.

---

## Ledger Step 4: Coherence As Bounded Phase Error

### Inputs
- Step 3
- `A5`

### Claim
A bound state exists only if delayed internal updates remain phase-compatible.

### Derivation
Consider two constituents with internal phase variables `phi_i(t)` and `phi_j(t)`.

If interaction is retarded, constituent `i` cannot respond to `phi_j(t)` directly, only to

`phi_j(t - tau_ij)`

where `tau_ij` is the causal delay between them.

Define a phase-lock error:

`Delta phi_ij(t) = phi_i(t) - phi_j(t - tau_ij) - constant`

A stable bound state requires this error to remain bounded:

`|Delta phi_ij(t)| < Delta phi_c`

for some admissible coherence threshold `Delta phi_c`.

If the error grows without bound or crosses the allowed threshold, the system cannot remain in the same coherent state.

Therefore:

stability = bounded retarded phase error  
collapse = coherence threshold exceeded

### Hidden assumptions check
- Introduces internal phase as the natural variable of retarded coherence.
- Does not yet assign the numerical threshold.

### Status
Accepted as the general mathematical form of causal coherence.

---

## Ledger Step 5: Matter As Stable Asynchronous Process

### Inputs
- Step 4

### Claim
Matter is not primary substance; it is stable causal coherence.

### Derivation
If a bound structure persists only while retarded phase-lock remains bounded, then the existence of a stable object is identical to successful long-lived coherence under finite delay.

Therefore matter is best defined as:

energy or excitation maintained in stable phase-locked asynchronous relation

The word "asynchronous" matters because no separated constituent shares a true global present with any other constituent.

### Hidden assumptions check
- This is an ontological deduction from the coherence criterion.
- Still does not specify the energy functional.

### Status
Accepted as the ontological definition of matter inside the theory.

---

## Ledger Step 6: Universal Failure Law

### Inputs
- Step 4
- Step 5

### Claim
The same mathematical failure condition underlies decoherence, confinement failure, and horizon formation.

### Derivation
If all stable structure is bounded retarded phase compatibility, then any state change triggered by exceeding that compatibility belongs to one general class:

required synchronization > available causal support

That one inequality can manifest differently at different scales:

- microscopic bound systems lose phase-lock,
- color systems string-break,
- macroscopic gravitational systems lose recoverable causal separability.

So one general rule appears:

collapse occurs when demanded causal synchronization exceeds available update capacity.

### Hidden assumptions check
- This is a unification step, not yet a full quantitative derivation.

### Status
Accepted as the master failure law.

---

## Ledger Step 7: Minimal Real-Time Wave Law

### Inputs
- Step 1
- Step 3
- `A5`

### Claim
The minimal free propagation law for a scalar carrier in the small-signal limit must be hyperbolic and Lorentz-compatible.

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

inside the effective Hamiltonian.

Therefore the electron interacts with a magnetic field because the external field shifts the allowed local spin phase-lock rate.

### Hidden assumptions check
- Spinor structure is introduced here as an empirical carrier fact.
- Full Dirac algebra is not derived from `P0` alone in this file.

### Status
Partially derived: the causal interpretation is clean, but the full spinor algebra still enters as an extra structural input.

---

## Ledger Step 11: Gravity As Universal Causal Bookkeeping

### Inputs
- Step 1
- Step 3
- Step 6
- universality of energy response

### Claim
If all energy modifies causal accessibility universally, the large-scale response must look like gravitational causal bookkeeping.

### Derivation
If clocks, rods, light, and matter all obey the same causal law, then the effect of energy on admissible relation cannot be species-specific.

A universal long-range causal response in the infrared is therefore forced toward a massless spin-2 structure if Lorentz compatibility and consistency are maintained.

In weak field form this yields a universal potential `Phi` and the standard first post-Newtonian metric structure with `gamma = 1`.

Interpretation:

geometry records altered causal latency rather than causing it.

### Hidden assumptions check
- The full spin-2 theorem is not re-proved here.
- Universality is added as a strong physical assumption.

### Status
Partially derived in structure; full tensor machinery still needs the stricter proof.

---

## Ledger Step 12: Micro/Macro Crossing And The Bridge Constant

### Inputs
- Step 6
- empirical scales `hbar`, `G`, `c`

### Claim
The micro coherence limit and macro saturation limit meet in a unique bridge quantity:

`B = hbar G / c^4`

### Derivation
The micro coherence length scales as

`xi ~ hbar c / E`

The macro gravitational saturation length scales as

`r_s ~ G E / c^4`

Set the two limiting lengths equal at the crossing point:

`hbar c / E = G E / c^4`

Then

`E^2 = hbar c^5 / G`

and the unique mixed quantity with dimensions of spacetime tile is

`B = hbar G / c^4`

### Hidden assumptions check
- Uses heuristic scaling forms for micro coherence and macro saturation.
- These forms are not yet independently rederived in this ledger.

### Status
Promising but not yet fully closed from `P0` alone.

---

## Ledger Step 13: Horizon Count And Energy

### Inputs
- Step 12
- area-based horizon degree assumption
- real cycle time assumption

### Claim
The causal-horizon law

`E = c^4 R / 2G`

follows from tile counting plus Lorentzian phase cycling.

### Derivation
Take

`l_P^2 = cB = hbar G / c^3`

Assume a horizon of radius `R` has

`N = A / (4 l_P^2) = pi R^2 / l_P^2`

with

`A = 4 pi R^2`

Use the real Lorentzian cycle time

`tau = 2 pi R / c`

Then the energy per degree is

`epsilon = hbar / tau = hbar c / (2 pi R)`

and

`E = N epsilon = c^4 R / (2G)`

Divide by

`V = 4 pi R^3 / 3`

to obtain

`rho = 3 c^4 / (8 pi G R^2)`

and for `R = c/H`:

`rho = 3 c^2 H^2 / (8 pi G)`

### Hidden assumptions check
- Area-count law is not yet derived from `P0` alone.
- Real cycle time `2 pi R / c` is a strong geometric-phase assumption.

### Status
The algebra is closed once these inputs are granted.

---

## What This File Proves So Far

The challenge is now stated correctly.

What already follows strongly from the first principle:

- Lorentzian local structure
- delay as primitive operational relation
- retarded admissible interaction
- coherence as bounded phase error
- collapse as synchronization failure
- matter as stable asynchronous coherence

What can be pushed further with a small number of named extra inputs:

- Schrodinger envelope dynamics
- gauge-covariant coupling
- magnetic spin coupling
- universal gravitational bookkeeping
- Bridge Constant crossing
- horizon energy density law

What still needs the hardest version of the proof:

- full spinor algebra from causality alone
- full gravitational tensor law from causality alone
- area law from causality alone
- exact horizon cycle factor from causality alone

---

## The Real Standard

The real standard is not:

"Can the theory be made to sound causal?"

The real standard is:

"How much of known physics can be forced out of the invariant light cone before any packaged equation is imported?"

That is the actual challenge now.
