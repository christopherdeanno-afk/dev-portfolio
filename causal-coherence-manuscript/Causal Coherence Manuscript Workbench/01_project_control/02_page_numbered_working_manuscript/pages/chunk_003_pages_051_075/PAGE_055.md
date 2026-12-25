# Page 055

Chunk: `chunk_003_pages_051_075`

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
