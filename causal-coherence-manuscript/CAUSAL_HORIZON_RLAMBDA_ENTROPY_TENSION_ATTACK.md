# Causal Horizon `R_Lambda`: Entropy-Balance And Tension-Threshold Attack

## Purpose
This file attacks the remaining vacuum-horizon scale `R_Lambda` from two directions:

1. entropy balance,
2. causal-tension threshold.

The aim is not to fake a full derivation if one is not there.

The aim is to see whether both routes collapse to the same missing object.

They do.

The result is:

Both attacks reduce the determination of `R_Lambda` to a single irreducible vacuum scale:

- either a vacuum encoding temperature `T_*`,
- or an equivalent vacuum surface tension `sigma_*`.

The two are dual.

That means the open problem is now much smaller than "derive all of cosmology."

It becomes:

derive one vacuum scale from the first principle.

---

## Part I. Starting Point

From the previous causal-horizon derivation:

`E(R) = c^4 R / 2G`

`rho(R) = 3 c^4 / (8 pi G R^2)`

and from the Bridge Constant:

`B = hbar G / c^4`

`l_P^2 = cB = hbar G / c^3`

The horizon information count is:

`N = A / (4 l_P^2)`

with

`A = 4 pi R^2`

so

`N = pi R^2 / l_P^2`

The question is:

What fixes the asymptotic vacuum horizon `R_Lambda`?

---

## Part II. Attack 1: Entropy Balance

### 1. Horizon entropy
The horizon entropy carried by the causal screen is

`S(R) = k_B A / (4 l_P^2)`

For a sphere:

`S(R) = k_B pi R^2 / l_P^2`

Using

`l_P^2 = hbar G / c^3`

this becomes

`S(R) = k_B pi c^3 R^2 / (hbar G)`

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

`rho_Lambda = 3 c^4 / (8 pi G R_Lambda^2)`

Substitute

`1 / R_Lambda^2 = 256 pi^2 G^2 sigma_*^2 / c^8`

to get

`rho_Lambda = 96 pi G sigma_*^2 / c^4`

So the late vacuum density is also quadratic in the irreducible vacuum surface tension.

### 4. Interpretation
The asymptotic horizon is the radius at which the local horizon tension has fallen to the irreducible tension that the vacuum can still sustain without opening new independent causal buffer.

That is the tension-threshold reading.

---

## Part V. Why The Two Attacks Are The Same Physics

The two closures look different, but they are actually dual.

From the entropy law:

`S = k_B A / (4 l_P^2)`

the entropy density on the horizon screen is

`s_h = dS/dA = k_B / (4 l_P^2)`

If the vacuum free-energy cost per horizon area is

`sigma_* = T_* s_h`

then

`sigma_* = k_B T_* / (4 l_P^2)`

Using

`l_P^2 = hbar G / c^3`

this becomes

`sigma_* = k_B T_* c^3 / (4 hbar G)`

Now insert this into the tension-threshold result:

`R_Lambda^(sigma) = c^4 / (16 pi G sigma_*)`

Then:

`R_Lambda^(sigma) = c^4 / [16 pi G (k_B T_* c^3 / 4 hbar G)]`

`R_Lambda^(sigma) = hbar c / (4 pi k_B T_*)`

which is exactly the free-energy entropy-balance result.

So:

`R_Lambda^(sigma) = R_Lambda^(S)`

The tension attack and the entropy-balance attack are the same closure written in two thermodynamic languages.

This is the main mathematical result of the file.

---

## Part VI. Numerical Vacuum Scale If Matched To The Observed Horizon

If one matches the asymptotic vacuum horizon to the observed scale

`R_Lambda ~ c/H_0`

with `H_0 ~ 70 km/s/Mpc`, then

`R_Lambda ~ 1.32 x 10^26 m`

### 1. Vacuum encoding temperature
Using the free-energy/entropy result

`R_Lambda = hbar c / (4 pi k_B T_*)`

gives

`T_* ~ 1.38 x 10^-30 K`

Using the update-quantum version

`R_Lambda = hbar c / (2 pi k_B T_*)`

gives

`T_* ~ 2.76 x 10^-30 K`

So the irreducible vacuum encoding temperature is in the `10^-30 K` range.

### 2. Vacuum surface tension
Using the tension-threshold result

`R_Lambda = c^4 / (16 pi G sigma_*)`

gives

`sigma_* ~ 1.82 x 10^16 N/m`

This looks huge in ordinary units, but it is the integrated surface tension of an extremely large causal screen.

### 3. Why this matters
These values are not random.

They tell us exactly what missing scale the theory must explain if it is to close `R_Lambda` from first principles:

- either a vacuum temperature of order `10^-30 K`,
- or an equivalent vacuum surface tension of order `10^16 N/m`.

That is dramatically more precise than saying "some cosmological evolution model is still missing."

---

## Part VII. What The Result Actually Is

The two attacks do **not** fully derive `R_Lambda` from the first principle alone.

But they do something important:

they prove that both closure routes collapse to the same one-parameter problem.

That one parameter can be written in three equivalent ways:

- `R_Lambda`,
- `T_*`,
- `sigma_*`.

And the conversion laws are:

`R_Lambda = hbar c / (4 pi k_B T_*)`

`R_Lambda = c^4 / (16 pi G sigma_*)`

`sigma_* = k_B T_* / (4 l_P^2)`

So the vacuum-horizon problem is now much tighter than before.

---

## Part VIII. Strongest Honest Claim

The strongest honest claim after attacking `R_Lambda` from both sides is:

The asymptotic vacuum horizon is fixed by a single irreducible vacuum scale. In entropy language it is a vacuum encoding temperature `T_*`; in mechanical language it is a vacuum surface tension `sigma_*`. Both closures give the same `R_Lambda`.

That means the next unsolved step is no longer "derive the whole cosmological history."

It is:

derive the unique vacuum encoding scale from the first principle of causal admissibility.

That is a far sharper target.

---

## Final Verdict

Attacking `R_Lambda` from entropy balance and from causal-tension threshold gives the same result.

The theory does not yet derive `R_Lambda` numerically from pure first principle.

But it has reduced the open problem to one vacuum constant, and both routes agree on what that constant means.

That is real progress.
