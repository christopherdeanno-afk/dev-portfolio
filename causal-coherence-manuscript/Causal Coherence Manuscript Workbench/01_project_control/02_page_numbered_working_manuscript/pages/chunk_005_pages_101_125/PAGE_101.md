# Page 101

Chunk: `chunk_005_pages_101_125`

It should be first order in time and analytic near the fixed point.

---

## Part III. The Minimal Causal Horizon ODE

The simplest first-order law satisfying all four conditions is:

`dR/dt = c (1 - R/R_Lambda)`

Why this law?

### 1. It respects the causal bound
Since `0 <= R <= R_Lambda` during the relaxation phase,

`0 <= dR/dt <= c`

### 2. It gives the correct origin behavior
For `R << R_Lambda`,

`dR/dt ~= c`

so

`R(t) ~= c t`

at early times.

### 3. It has the required vacuum fixed point
At

`R = R_Lambda`

we get

`dR/dt = 0`

So `R_Lambda` is a stable asymptotic causal horizon.

### 4. It is the minimal linear relaxation form
If the growth rate must vanish at the fixed point and equal `c` at zero radius, the lowest-order admissible interpolation is linear in the available causal slack:

`causal slack = 1 - R/R_Lambda`

So the horizon growth rate is:

`max causal rate * remaining causal slack`

This is exactly:

`dR/dt = c (1 - R/R_Lambda)`

### Interpretation
The horizon grows at the maximal causal rate when far from vacuum saturation. As the horizon approaches the asymptotic vacuum scale, the remaining room for genuinely new independent causal buffer shrinks linearly to zero.

That is the first-principles physical meaning of the equation.

---

## Part IV. Source-Sink Form Of The Same Law

The horizon energy law is

`E(R) = c^4 R / 2G`

Differentiate:

`dE/dt = (c^4 / 2G) dR/dt`

Insert the minimal horizon ODE:

`dE/dt = (c^4 / 2G) c (1 - R/R_Lambda)`

`dE/dt = c^5 / 2G - (c^5 / 2G) (R/R_Lambda)`

So the horizon evolution can be written as:

`dE/dt = S_0 - L(R)`

with

`S_0 = c^5 / 2G`

and

`L(R) = (c^5 / 2G) (R/R_Lambda)`

### Meaning of the terms

#### Source
`S_0 = c^5 / 2G`

is the maximal causal-horizon encoding power.

It is what you get if new causal buffer is opening at the maximum admissible rate `c`.

#### Sink
`L(R) = (c^5 / 2G) (R/R_Lambda)`

is the fraction of that budget consumed by maintaining the already-established vacuum horizon structure as the system approaches saturation.

At the fixed point:

`R = R_Lambda`

so

`S_0 = L(R_Lambda)`

and therefore

`dE/dt = 0`

This is exactly the vacuum/de Sitter balance condition.

---

## Part V. Explicit Solution

Solve

`dR/dt = c (1 - R/R_Lambda)`

Separate variables:

`dR / (1 - R/R_Lambda) = c dt`

or

`R_Lambda dR / (R_Lambda - R) = c dt`

Integrate:

`- R_Lambda ln(R_Lambda - R) = c t + constant`

Choose `R(0) = 0`. Then

`constant = - R_Lambda ln R_Lambda`

So:

`ln[(R_Lambda - R)/R_Lambda] = - c t / R_Lambda`

Therefore:

`R(t) = R_Lambda [1 - exp(-c t / R_Lambda)]`

Define

`t_Lambda = R_Lambda / c`

Then:

`R(t) = R_Lambda [1 - exp(-t/t_Lambda)]`

---

## Part VI. Early-Time Limit

For `t << t_Lambda`:

`exp(-t/t_Lambda) ~= 1 - t/t_Lambda`

So:

`R(t) ~= R_Lambda [1 - (1 - t/t_Lambda)]`

`R(t) ~= R_Lambda (t/t_Lambda)`
