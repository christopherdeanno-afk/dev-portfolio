# Page 102

Chunk: `chunk_005_pages_101_125`

Since `t_Lambda = R_Lambda/c`, this becomes

`R(t) ~= c t`

So the theory automatically reproduces the causal age horizon at early times.

This is important:

the age-horizon/coasting branch is not separately inserted.
It is the small-`t` limit of the same equation.

---

## Part VII. Late-Time Limit

For `t >> t_Lambda`:

`exp(-t/t_Lambda) -> 0`

so

`R(t) -> R_Lambda`

Therefore the horizon approaches a constant asymptotic radius.

This is the vacuum fixed-point branch the theory needed.

No extra de Sitter radius was inserted as a geometry-first assumption.

It appears as the stable saturation scale of the causal-horizon relaxation law.

---

## Part VIII. Density Evolution

Insert the solution into the density law:

`rho(R) = 3 c^4 / (8 pi G R^2)`

with

`R(t) = R_Lambda [1 - exp(-t/t_Lambda)]`

Then:

`rho(t) = 3 c^4 / {8 pi G R_Lambda^2 [1 - exp(-t/t_Lambda)]^2}`

### Early time
For `t << t_Lambda`,

`R(t) ~= ct`

so

`rho(t) ~= 3 c^4 / [8 pi G (c^2 t^2)]`

`rho(t) ~= 3 c^2 / (8 pi G t^2)`

This is exactly the coasting causal-age result.

### Late time
For `t >> t_Lambda`,

`R(t) -> R_Lambda`

so

`rho(t) -> rho_Lambda = 3 c^4 / (8 pi G R_Lambda^2)`

So the same law flows from:

- an early `t^-2` total horizon background,
- to a late constant vacuum density.

That is a strong result.

---

## Part IX. Recovering `H(t)` As A Consequence

If the horizon radius is identified kinematically as

`R = c/H`

then the solution implies

`H(t) = c / R(t)`

`H(t) = c / {R_Lambda [1 - exp(-t/t_Lambda)]}`

Define

`H_Lambda = c / R_Lambda`

Then:

`H(t) = H_Lambda / [1 - exp(-H_Lambda t)]`

### Early time
For `H_Lambda t << 1`,

`1 - exp(-H_Lambda t) ~= H_Lambda t`

so

`H(t) ~= 1/t`

### Late time
For `H_Lambda t >> 1`,

`H(t) -> H_Lambda`

So the theory naturally yields:

- early coasting-like `H ~ 1/t`,
- late vacuum `H = constant`.

This is exactly the qualitative bridge that was missing.

---

## Part X. Effective Equation Of State

There is a very clean result here.

Take

`rho(R) = A/R^2`

with

`A = 3 c^4 / (8 pi G)`

Differentiate:

`dot(rho) = -2 A dot(R) / R^3`

Since `rho = A/R^2`, this is

`dot(rho) = -2 rho dot(R)/R`

Now if

`H = c/R`

then

`dot(rho) = -2 rho H dot(R)/c`

Use the continuity equation

`dot(rho) + 3 H (rho + p) = 0`

Substitute:

`-2 rho H dot(R)/c + 3H(rho + p) = 0`

Divide by `H rho`:

`-2 dot(R)/c + 3(1 + w) = 0`

where

`w = p/rho`

So:

`w = -1 + (2/3) dot(R)/c`

This is a major result.

It means the effective equation of state is determined directly by how fast the causal horizon is still growing.

### Apply the ODE
Using

`dot(R) = c(1 - R/R_Lambda)`

gives

`w(R) = -1 + (2/3)(1 - R/R_Lambda)`

So:

`w(R) = -1/3 - (2/3)(R/R_Lambda)`

Since

`R(t) = R_Lambda [1 - exp(-t/t_Lambda)]`

this becomes
