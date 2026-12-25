# Page 067

Chunk: `chunk_003_pages_051_075`

### Claim
If the rank-2 field is to mediate a universal long-range causal modification without introducing unphysical local negative-energy modes, it must behave as a massless spin-2 field with gauge redundancy.

### 1. Long-range requirement
Gravity is observed as long-range. A massive mediator would generate Yukawa suppression:

`exp(-m_g r)`

which would impose a finite interaction range.

So if gravity is the universal large-scale causal bookkeeping field, its long-range component must be effectively massless:

`m_g = 0`

### 2. Degree-of-freedom problem
A generic symmetric `h_mu_nu` in four dimensions has `10` components.

But not all of these can be physical propagating modes if the theory is to remain causal and stable. Some combinations otherwise behave like ghosts or constraint-violating longitudinal excitations.

The standard cure is gauge redundancy:

`h_mu_nu -> h_mu_nu + partial_mu xi_nu + partial_nu xi_mu`

which removes unphysical polarizations and leaves the propagating spin-2 content.

In causal-coherence language:

the field that records universal delay structure cannot have freely propagating arbitrary coordinate artifacts as physical modes.

### 3. Conservation requirement
If the field couples to a source `S_mu_nu`, gauge invariance requires source conservation:

`partial_mu S^mu_nu = 0`

The unique universal conserved source available for all matter is the stress-energy tensor:

`T_mu_nu`

So universal causal bookkeeping must couple to `T_mu_nu`, not to a species-specific current.

### Result
Universal long-range causal geometry forces the infrared mediator toward the massless spin-2 class coupled to `T_mu_nu`.

---

## Part IV. Weak-Field Gravity From Universal Causal Response

### Claim
The weak-field retarded response must take the linearized Einstein/Fierz-Pauli form.

### 1. Trace-reversed variable
Define

`bar(h)_mu_nu = h_mu_nu - (1/2) eta_mu_nu h`

with

`h = eta^mu_nu h_mu_nu`

In Lorenz gauge:

`partial^mu bar(h)_mu_nu = 0`

the linear massless spin-2 field equation with retarded support is

`Box bar(h)_mu_nu = -(16 pi G / c^4) T_mu_nu`

### 2. Static weak source
For a slow nonrelativistic source:

`T_00 ~= rho c^2`

`T_0i ~= 0`

`T_ij << T_00`

The `00` component becomes

`nabla^2 bar(h)_00 = -(16 pi G / c^2) rho`

Define the Newtonian potential `Phi` by

`nabla^2 Phi = 4 pi G rho`

Then the solution is

`bar(h)_00 = -4 Phi / c^2`

and, after undoing trace reversal,

`h_00 = 2 Phi / c^2`

`h_ij = 2 Phi / c^2 delta_ij`

so the weak-field metric reads

`g_00 = -c^2 (1 + 2 Phi / c^2)`

`g_ij = (1 - 2 Phi / c^2) delta_ij`

### 3. Why `gamma = 1` is forced
The post-Newtonian parameter `gamma` measures how much spatial curvature accompanies temporal curvature.

In many ad hoc alternatives, time and space get different coefficients by hand:

`g_00 = -c^2 (1 + 2 Phi / c^2)`

`g_ij = (1 - 2 gamma Phi / c^2) delta_ij`

But in the spin-2 construction, both coefficients are linked by the same field and the same gauge structure. You do not get to tune them independently.

Therefore:

`gamma = 1`

follows automatically from universal massless spin-2 bookkeeping.

### 4. Causal interpretation
This is exactly what the theory wanted:
