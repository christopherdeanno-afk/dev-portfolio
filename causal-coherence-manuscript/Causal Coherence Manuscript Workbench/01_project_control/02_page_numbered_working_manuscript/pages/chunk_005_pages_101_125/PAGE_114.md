# Page 114

Chunk: `chunk_005_pages_101_125`

This is the IR coherence length of the color field.

### 2. String-breaking / full coherence-loss scale
`r_* ~ alpha xi`

with `alpha ~ 2-3`.

This is the first fully formed causal breakdown scale of the flux tube.

### 3. Hadronic coherence size
In practice, this is around the pion/proton femtometer scale, roughly `1-2 fm`.

For vacuum closure, the more relevant object is likely not the bare IR seed `xi`, but the first **fully formed** coherent patch size:

`L_c := r_*`

because this is the scale at which the theory says causal coherence becomes materially real and macroscopically stabilized.

So the rest of this file uses a general `L_c`, and later compares `xi` versus `r_*`.

---

## Part III. Attack 1: Entropy Dilution Of A Micro Coherent Patch

### Claim
If one fully coherent micro patch must be encoded across Bridge cells, the corresponding vacuum encoding temperature is the micro temperature diluted by the number of Bridge cells needed to resolve that patch.

### 1. Micro coherence temperature
Take the same causal leakage / persistence rule already used for horizon temperature scaling.

At a coherence scale `L_c`, the minimum energy of a mode that just remains containable is

`epsilon_c ~ hbar c / (4 pi L_c)`

So define the micro coherence temperature:

`k_B T_c = hbar c / (4 pi L_c)`

### 2. Bridge-cell count across one coherent patch
The patch carries a transverse area

`A_c ~ 4 pi L_c^2`

The number of Bridge cells needed to encode it is therefore

`N_c = A_c / (4 l_P^2)`

so

`N_c = pi L_c^2 / l_P^2`

### 3. Diluted vacuum encoding temperature
If the late vacuum scale corresponds to the micro patch temperature diluted across the full Bridge-cell multiplicity of one coherent patch, then

`T_* = T_c / N_c`

So:

`k_B T_* = [hbar c / (4 pi L_c)] [l_P^2 / (pi L_c^2)]`

`k_B T_* = hbar c l_P^2 / (4 pi^2 L_c^3)`

### 4. Convert back to horizon scale
From the previous entropy/tension closure:

`R_Lambda = hbar c / (4 pi k_B T_*)`

Insert the diluted temperature:

`R_Lambda = hbar c / [4 pi (hbar c l_P^2 / 4 pi^2 L_c^3)]`

`R_Lambda = pi L_c^3 / l_P^2`

### Result
The entropy-dilution route gives

`R_Lambda^(S) = pi L_c^3 / l_P^2`

---

## Part IV. Attack 2: Bridge-Cell Persistence Surface Tension

### Claim
If the asymptotic vacuum horizon is fixed when the horizon surface tension falls to the persistence tension of a single fully coherent micro patch, the same cubic-over-Planck-area law follows.

### 1. Micro persistence energy
Use the same micro containment energy:

`epsilon_c = hbar c / (4 pi L_c)`

### 2. Micro patch screen area
Take the transverse patch area:

`A_c = 4 pi L_c^2`

Then the micro persistence surface tension is

`sigma_c = epsilon_c / A_c`

So:

`sigma_c = [hbar c / (4 pi L_c)] / [4 pi L_c^2]`

`sigma_c = hbar c / (16 pi^2 L_c^3)`

### 3. Horizon surface tension
From the causal-horizon energy law:
