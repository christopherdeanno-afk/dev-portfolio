# Causal Coherence: New Math Fallout Pass

## Status

This is a derived-note pass, not a finished proof.

The goal is to separate:

1. math already produced by the theory,
2. direct algebraic fallout from that math,
3. genuinely new candidate identities worth testing harder.

No new physical constants are introduced here.

---

## Existing Strong Math Produced By The Theory

The preserved files already contain these main mathematical structures.

### 1. Light-cone primitive

The starting primitive is:

`P0`: physically admissible influence is constrained by a real invariant light cone with limiting speed `c`.

From this, the strict ledger builds:

`ds^2 = c^2 dt^2 - dx^2 - dy^2 - dz^2`

and the operational latency rule:

`d = c Delta t`.

### 2. Retarded coherence condition

Stable structure is treated as bounded delayed phase error:

`|Delta phi_retarded| < phi_crit`.

This becomes the shared failure rule:

coherence fails when retarded update demand exceeds the causal synchronization window.

### 3. Delay-loop string-breaking law

The QCD delay-loop branch gives:

`r_* = alpha xi`

and

`alpha = pi gamma_eff / 2`.

### 4. Bridge suppression

The Bridge file gives:

`B = hbar G / c^4`

`l_P^2 = c B = hbar G / c^3`

`delta_B = G E^2 / (hbar c^5) = l_P^2 / xi^2`

where

`xi = hbar c / E`.

### 5. Collective Bridge onset

The exact collective onset identity is:

`N_xi delta_B = 1`

with

`N_xi = xi^2 / l_P^2`.

This says one coherence patch contains exactly enough Bridge faces for the tiny local Bridge suppression to sum to order unity.

### 6. Bridge-suppressed IR tension

The effective line tension follows as:

`tau_max = c^4 / G`

`sigma_eff = tau_max delta_B = E^2 / (hbar c) = hbar c / xi^2`.

Then the retarded virial relation is compatible:

`m_eff = sqrt(sigma_eff hbar c) = E`.

### 7. Micro-macro horizon map

The horizon closure branch gives:

`R_Lambda = beta L_c^3 / l_P^2`

where:

- `L_c` is the first fully formed stable coherence patch,
- `beta` is the geometry/update coefficient.

The beta attack factorizes:

`beta = a b / d`

and the strongest internal branch is:

`beta = 4pi`.

### 8. Six-burden branch

The current strongest selector is:

`alpha^2 = 6`

so:

`alpha = sqrt(6)`

`gamma_eff = 2 sqrt(6) / pi`

and, with `beta = 4pi`:

`beta alpha^3 = 24 pi sqrt(6)`.

This gives:

`R_Lambda = 24 pi sqrt(6) xi^3 / l_P^2`

and

`H_Lambda = c / R_Lambda`.

---

## New Fallout 1: Horizon Radius As A Micro Bridge-Count Law

Define the Bridge-cell count of the fully formed coherence patch:

`N_c = A_c / (4 l_P^2)`

with

`A_c = 4 pi L_c^2`.

Therefore:

`N_c = pi L_c^2 / l_P^2`.

Start from the already-derived horizon map:

`R_Lambda = beta L_c^3 / l_P^2`.

Rewrite it using `N_c`:

`L_c^2 / l_P^2 = N_c / pi`

so:

`R_Lambda = beta L_c (L_c^2 / l_P^2)`

`R_Lambda = (beta / pi) N_c L_c`.

Therefore the branch table becomes:

- if `beta = pi`, then `R_Lambda = N_c L_c`,
- if `beta = 2pi`, then `R_Lambda = 2 N_c L_c`,
- if `beta = 4pi`, then `R_Lambda = 4 N_c L_c`.

### Preferred branch result

For the full round-trip branch:

`R_Lambda = 4 N_c L_c`.

This is new in compact form.

The horizon radius is not just "large."

It is exactly four micro-patch Bridge-cell counts laid end-to-end, in the preferred branch.

---

## New Fallout 2: Horizon Entropy Is Cubic In The Micro Patch Count

The horizon entropy count is:

`S_Lambda = A_Lambda / (4 l_P^2)`

with

`A_Lambda = 4 pi R_Lambda^2`.

So:

`S_Lambda = pi R_Lambda^2 / l_P^2`.

Use:

`R_Lambda = (beta / pi) N_c L_c`

and

`L_c^2 / l_P^2 = N_c / pi`.

Then:

`S_Lambda = pi [(beta^2 / pi^2) N_c^2 L_c^2] / l_P^2`

`S_Lambda = (beta^2 / pi) N_c^2 (L_c^2 / l_P^2)`

`S_Lambda = (beta^2 / pi^2) N_c^3`.

### Preferred branch result

For `beta = 4pi`:

`S_Lambda = 16 N_c^3`.

This is the cleanest new counting identity found in this pass.

It says:

the macro horizon entropy is the cube of the micro coherent patch Bridge-count, times the round-trip branch factor `16`.

That is not a fitted number.

It follows directly from:

1. area counting at the micro patch,
2. cubic micro-to-macro horizon scaling,
3. area counting at the macro horizon.

---

## New Fallout 3: Time-Cube Law

Write the coherence time of the fully formed patch as:

`tau_c = L_c / c`.

Write the Planck time as:

`t_P = l_P / c`.

From:

`R_Lambda = beta L_c^3 / l_P^2`

divide by `c`:

`t_Lambda = R_Lambda / c`

`t_Lambda = beta L_c^3 / (c l_P^2)`.

Since:

`L_c = c tau_c`

and

`l_P^2 = c^2 t_P^2`,

we get:

`t_Lambda = beta tau_c^3 / t_P^2`.

### Preferred branch result

For `beta = 4pi`:

`t_Lambda = 4pi tau_c^3 / t_P^2`.

For the six-burden branch, where `L_c = alpha xi` and `alpha = sqrt(6)`:

`t_Lambda = 24 pi sqrt(6) tau_xi^3 / t_P^2`.

This is a pure time-domain version of the micro-to-macro map.

---

## New Fallout 4: Vacuum Density Becomes A Sixth-Power QCD Law

The horizon density law is:

`rho_Lambda = 3 c^4 / (8 pi G R_Lambda^2)`.

Use:

`R_Lambda = beta alpha^3 xi^3 / l_P^2`

and:

`xi = hbar c / E`

where `E = m_eff` in energy units.

Then:

`H_Lambda = c / R_Lambda`

becomes:

`H_Lambda = G E^3 / (beta alpha^3 hbar^2 c^5)`.

Therefore:

`rho_Lambda = 3 G E^6 / (8 pi beta^2 alpha^6 hbar^4 c^8)`.

### Preferred branch result

For:

`alpha^2 = 6`

and

`beta = 4pi`,

we have:

`beta^2 alpha^6 = 3456 pi^2`.

Therefore:

`rho_Lambda = G E^6 / (9216 pi^3 hbar^4 c^8)`.

This is a sharp fallout:

the late vacuum density scales like the sixth power of the QCD coherence energy.

So:

`Delta rho_Lambda / rho_Lambda = 6 Delta E / E`.

The closure is highly sensitive to the exact QCD coherence gap.

---

## New Fallout 5: Cosmological Constant And Acceleration Scale

Using:

`Lambda = 3 / R_Lambda^2 = 3 H_Lambda^2 / c^2`,

the general energy-form result is:

`Lambda = 3 G^2 E^6 / (beta^2 alpha^6 hbar^4 c^12)`.

Preferred six-burden branch:

`Lambda = G^2 E^6 / (1152 pi^2 hbar^4 c^12)`.

The corresponding acceleration scale is:

`a_Lambda = c H_Lambda`

so:

`a_Lambda = G E^3 / (beta alpha^3 hbar^2 c^4)`.

Preferred branch:

`a_Lambda = G E^3 / (24 pi sqrt(6) hbar^2 c^4)`.

This gives a clean microphysical expression for the cosmic acceleration scale.

---

## Numerical Check Of The Preferred Branch

Using:

`alpha = sqrt(6)`

`beta = 4pi`

and standard constants:

| `E = m_eff` | `xi` | `L_c = alpha xi` | `R_Lambda` | `H_Lambda` | `a_Lambda` |
|---:|---:|---:|---:|---:|---:|
| `315 MeV` | `0.6264 fm` | `1.5344 fm` | `1.7380e26 m` | `53.23 km/s/Mpc` | `5.171e-10 m/s^2` |
| `330 MeV` | `0.5980 fm` | `1.4647 fm` | `1.5116e26 m` | `61.20 km/s/Mpc` | `5.946e-10 m/s^2` |
| `340 MeV` | `0.5804 fm` | `1.4216 fm` | `1.3821e26 m` | `66.93 km/s/Mpc` | `6.503e-10 m/s^2` |
| `345 MeV` | `0.5720 fm` | `1.4010 fm` | `1.3229e26 m` | `69.93 km/s/Mpc` | `6.794e-10 m/s^2` |
| `350 MeV` | `0.5638 fm` | `1.3810 fm` | `1.2670e26 m` | `73.01 km/s/Mpc` | `7.094e-10 m/s^2` |

The `340-345 MeV` coherence window lands directly in the `67-70 km/s/Mpc` range.

---

## Best New Candidate Result

The strongest new mathematical compression found in this pass is:

`R_Lambda = 4 N_c L_c`

and

`S_Lambda = 16 N_c^3`

where:

`N_c = pi L_c^2 / l_P^2`.

This looks like a real Causal Coherence result because it converts the micro-macro law into a pure Bridge-cell counting statement.

It also fits the ontology:

- local coherent patch = area count,
- macro horizon radius = repeated causal-register count,
- macro horizon entropy = cubic closure of the micro patch count.

This should be treated as a new candidate lemma for the manuscript.

---

## What Still Needs Pressure

These identities depend on:

1. `R_Lambda = beta L_c^3 / l_P^2`,
2. the Bridge-cell count `N_c = A_c / (4 l_P^2)`,
3. the preferred `beta = 4pi` branch,
4. the six-burden branch if one substitutes `L_c = sqrt(6) xi`.

So the next hard target is still:

prove the physical necessity of the exact patch count and the exact `beta = 4pi` coefficient.

But the algebraic fallout is now sharper than before.
