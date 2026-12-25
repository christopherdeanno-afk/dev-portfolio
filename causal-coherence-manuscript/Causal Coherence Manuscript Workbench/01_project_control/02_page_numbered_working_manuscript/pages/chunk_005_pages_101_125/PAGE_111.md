# Page 111

Chunk: `chunk_005_pages_101_125`

### 2. Horizon free energy
If there is an irreducible vacuum encoding temperature `T_*`, then the natural quantity to extremize is the free energy

`F(R) = E(R) - T_* S(R)`

with

`E(R) = c^4 R / 2G`

and

`S(R) = k_B pi c^3 R^2 / (hbar G)`

### 3. Extremize
Set

`dF/dR = 0`

Compute:

`dE/dR = c^4 / 2G`

`dS/dR = 2 pi k_B c^3 R / (hbar G)`

So:

`c^4 / 2G = T_* [2 pi k_B c^3 R / (hbar G)]`

Cancel `G` and solve for `R`:

`R = hbar c / (4 pi k_B T_*)`

Therefore the entropy-balance vacuum scale is

`R_Lambda^(S) = hbar c / (4 pi k_B T_*)`

### 4. Equivalent density form
Insert this into the density law:

`rho_Lambda = 3 c^4 / (8 pi G R_Lambda^2)`

Then

`1 / R_Lambda^2 = 16 pi^2 k_B^2 T_*^2 / (hbar^2 c^2)`

So:

`rho_Lambda = 6 pi c^2 k_B^2 T_*^2 / (hbar^2 G)`

This is a useful result:

the late vacuum density is quadratic in the irreducible vacuum encoding temperature.

### 5. Interpretation
The asymptotic vacuum horizon is the radius at which the horizon energy gain from enlarging the causal buffer is exactly balanced by the entropic cost of maintaining that buffer as a physical screen.

That is a genuine closure principle.

---

## Part III. Entropy-Balance Variant: Update Quantum Closure

There is a closely related route that uses the horizon update energy per degree directly.

From the causal-cycle argument:

`tau = 2 pi R / c`

`epsilon(R) = hbar / tau = hbar c / (2 pi R)`

If the vacuum has an irreducible encoding energy

`epsilon_* = k_B T_*`

then a fixed-point horizon can be defined by

`epsilon(R_Lambda) = epsilon_*`

So:

`hbar c / (2 pi R_Lambda) = k_B T_*`

which gives

`R_Lambda^(epsilon) = hbar c / (2 pi k_B T_*)`

This differs from the free-energy result by a factor of `2`.

That factor-of-two ambiguity is not a disaster. It comes from which thermodynamic quantity is taken as fundamental:

- `dE/dS` closure,
- or single-degree update-energy closure.

The two routes agree on the main point:

`R_Lambda proportional to 1/T_*`

So both entropy-based attacks collapse to the same missing vacuum scale, up to a convention-level factor.

---

## Part IV. Attack 2: Causal-Tension Threshold

### 1. Horizon surface tension
Take the horizon energy law

`E(R) = c^4 R / 2G`

and differentiate it with respect to area:

`A = 4 pi R^2`

`dA/dR = 8 pi R`

So:

`sigma_h(R) = dE/dA = (dE/dR)/(dA/dR)`

`sigma_h(R) = [c^4 / 2G] / [8 pi R]`

`sigma_h(R) = c^4 / (16 pi G R)`

This is the local horizon surface tension implied by the causal-horizon energy law.

### 2. Vacuum threshold
If the vacuum has an irreducible causal surface tension `sigma_*`, then the asymptotic horizon is fixed by

`sigma_h(R_Lambda) = sigma_*`

Hence:

`c^4 / (16 pi G R_Lambda) = sigma_*`

and therefore

`R_Lambda^(sigma) = c^4 / (16 pi G sigma_*)`

### 3. Equivalent density form
Use the density law:
