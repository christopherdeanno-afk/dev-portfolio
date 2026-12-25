# Page 064

Chunk: `chunk_003_pages_051_075`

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
