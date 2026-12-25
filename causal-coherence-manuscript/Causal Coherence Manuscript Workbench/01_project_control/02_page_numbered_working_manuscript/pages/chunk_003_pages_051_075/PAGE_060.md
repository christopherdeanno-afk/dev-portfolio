# Page 060

Chunk: `chunk_003_pages_051_075`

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
