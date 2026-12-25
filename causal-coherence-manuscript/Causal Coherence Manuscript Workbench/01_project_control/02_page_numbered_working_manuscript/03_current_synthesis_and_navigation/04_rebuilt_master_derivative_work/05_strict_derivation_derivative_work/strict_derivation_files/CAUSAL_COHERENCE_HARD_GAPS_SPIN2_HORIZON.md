# Causal Coherence: Hard-Gap Closure Attempt

## Purpose
This file pushes hardest on the two places where the strict derivation still had visible gaps:

1. Why universal causal bookkeeping should become a massless spin-2 metric response.
2. Why the horizon count should be area-based, why the factor `1/4` appears, and why the real-time cycle should be `2 pi R / c`.

This is the "go ham" file.

It does not pretend to have fully closed every theorem from `P0` alone.  
It does try to push the structure as far as possible without slipping back into textbook-first logic.

The primitive remains:

`P0`: physically admissible influence is constrained by a real invariant light cone with limiting speed `c`.

---

## Part I. What Must Be Closed

From `CAUSAL_COHERENCE_STRICT_STEPS_1_TO_13.md`, the main remaining gaps were:

- full closure of gravity from causal universality,
- closure of area-counting from horizon causal structure,
- closure of the `1/4` factor,
- closure of the `2 pi R / c` cycle time.

The strategy here is:

- derive the **kind** of object that can modify causal structure universally,
- derive the **kind** of boundary quantity that can carry independent horizon information,
- then close the constants by demanding consistency between local tile logic and global saturation.

---

## Part II. Why Gravity Cannot Be Scalar Or Vector In This Framework

### Claim
If causal accessibility is modified universally for all energy and all clocks, the mediator cannot be purely scalar or purely vector. The admissible universal cone-modifier must be rank-2.

### 1. Scalar failure
Suppose the only gravitational field were a scalar `phi` that multiplies the flat metric conformally:

`g_mu_nu = Omega^2(x) eta_mu_nu`

with

`Omega^2(x) = 1 + 2 phi(x) + ...`

Now take a null ray. Since

`eta_mu_nu dx^mu dx^nu = 0`

it follows immediately that

`g_mu_nu dx^mu dx^nu = Omega^2 eta_mu_nu dx^mu dx^nu = 0`

So a pure conformal rescaling preserves null cones exactly.

That means:

- light does not see a changed cone orientation,
- null trajectories do not acquire the full observed spatial bending structure,
- the field can rescale clock rates, but it cannot fully account for universal gravitational lensing and Shapiro geometry.

In causal-coherence language:

a pure scalar can alter the rate on the cone, but it does not sufficiently alter the cone geometry itself.

So scalar-only gravity is too weak structurally.

### 2. Vector failure
Suppose instead the universal gravitational interaction were mediated by a vector `A_mu` in analogy with electromagnetism.

Then the source would be a current `J^mu`. But a vector theory has two immediate problems:

1. vector charges of one sign repel,
2. the coupling is naturally to a conserved charge current, not to total stress-energy.

Gravity, by contrast, is:

- universally attractive for positive energy densities,
- sourced by energy, momentum, pressure, and stress,
- and must affect light, massive matter, and clocks with the same structural rule.

A vector cannot do this cleanly:

- it singles out a direction,
- it distinguishes charge sign,
- and it does not naturally perturb the quadratic spacetime interval itself.

In causal language:

a vector can carry transport information, but it cannot serve as the universal symmetric modifier of causal accessibility.

### 3. Rank-2 necessity
The local causal interval is quadratic in displacements:

`ds^2 = g_mu_nu dx^mu dx^nu`

So the minimal field that universally perturbs causal structure itself must enter as a symmetric rank-2 object:

`g_mu_nu = eta_mu_nu + h_mu_nu`

This is already enough to see the basic point:

- scalar is too little,
- vector is the wrong kind,
- symmetric rank-2 is the minimal object that directly modifies causal geometry for all worldlines.

### Result
Universal cone modification points directly to a symmetric rank-2 field.

---

## Part III. Why The Rank-2 Field Must Be Massless And Gauge-Like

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

- energy changes delay structure universally,
- the record of that change is metric perturbation,
- light cones tip and stretch,
- geometry is not primary substance but causal bookkeeping.

### Result
The weak-field gravity branch is much tighter when read as the unique universal cone-perturbing massless spin-2 response.

---

## Part V. Horizon Formation As Loss Of Recoverable Null Escape

### Claim
The horizon appears where outward causal recovery for distant observers fails.

### 1. Radial null condition
Take the Schwarzschild-form weak-to-strong continuation:

`ds^2 = -(1 - 2GM/(rc^2)) c^2 dt^2 + (1 - 2GM/(rc^2))^(-1) dr^2 + r^2 dOmega^2`

For radial null propagation:

`0 = -(1 - 2GM/(rc^2)) c^2 dt^2 + (1 - 2GM/(rc^2))^(-1) dr^2`

Hence

`dr/dt = +- c (1 - 2GM/(rc^2))`

At

`r = 2GM/c^2`

the outward coordinate rate vanishes:

`dr/dt = 0`

This is the causal meaning of the horizon:

outward escape becomes unrecoverable for the external time bookkeeping.

### 2. Energy-radius relation
Set

`R = 2GM/c^2`

Then

`M = c^2 R / 2G`

and

`E = Mc^2 = c^4 R / 2G`

So the horizon already carries a direct energy-radius law before the tile counting branch is invoked.

### Result
The black-hole mirror law

`E = c^4 R / 2G`

is not an arbitrary insertion. It is the energy-radius expression of causal escape failure.

---

## Part VI. Why Horizon Information Must Scale As Area

### Claim
Independent horizon information scales with area, not volume, because a horizon is a null boundary and independent data live only transversely.

### 1. Null-generator argument
A horizon is generated by null directions.

Along a given null generator, points are causally linked by propagation along that same generator. They are therefore not independent degrees of freedom in the same way that separate transverse generators are.

Put differently:

- moving along the generator evolves existing boundary data,
- moving across generators changes which independent causal channel you are on.

Therefore the independent bookkeeping resides on the transverse 2-surface of the horizon, not in a 3-volume.

### 2. Screen-space argument
At each horizon point, the null direction itself is already fixed by the generator. The remaining independent local directions are the two transverse ones spanning the screen space.

So the natural measure of independent horizon channels is:

`dN proportional to dA`

not

`dV`

### 3. Holographic reading inside the theory
This is not imported from holography as fashionable slogan. It follows from the kinematic fact that a causal boundary is codimension-one but null, and its independent state labels are transverse.

### Result
Area scaling is the natural causal count for horizon information.

---

## Part VII. Why The Elementary Horizon Cell Is `l_P^2 = cB`

### Claim
If `B` is the minimum spacetime update tile, the elementary transverse horizon face is `cB`.

### 1. Dimensions
The Bridge Constant has dimensions:

`[B] = length x time`

But a horizon count needs a transverse spatial face.

Multiplying by `c` converts the temporal leg of the minimum update tile into a null-propagation length:

`cB`

with dimensions of area.

### 2. Physical meaning
The Bridge Constant is the minimum local causal update tile. On a null boundary, the propagation direction is already fixed by the generator. What remains to distinguish independent channels is the transverse face attached to one null update.

That transverse face is:

`A_cell = cB = hbar G / c^3 = l_P^2`

So Planck area is not independent of the Bridge Constant. It is the spatial face of the minimum causal update tile.

### Result
The horizon cell scale follows naturally from the Bridge Constant.

---

## Part VIII. Deriving The `1/4` Factor By Global-Local Consistency

### Claim
The quarter factor is fixed by demanding consistency between:

- local area-cell counting,
- real-time update cost per degree,
- and the global horizon saturation law `E = c^4 R / 2G`.

### 1. Start with an undetermined coefficient
Let

`N = alpha A / l_P^2`

with `A = 4 pi R^2`

and unknown dimensionless coefficient `alpha`.

### 2. Use real-time update cost
Take the update energy per horizon degree to be

`epsilon = hbar / tau`

where `tau` is the physical cycle time of one horizon update.

If later we set

`tau = 2 pi R / c`

then

`epsilon = hbar c / (2 pi R)`

### 3. Total count energy
Then

`E_count = N epsilon`

`E_count = alpha (4 pi R^2 / l_P^2) (hbar c / 2 pi R)`

`E_count = alpha (2 hbar c R / l_P^2)`

Using

`l_P^2 = hbar G / c^3`

gives

`E_count = alpha (2 c^4 R / G)`

### 4. Match to horizon saturation
From Part V:

`E_hor = c^4 R / 2G`

Demand

`E_count = E_hor`

Then

`alpha (2 c^4 R / G) = c^4 R / 2G`

so

`alpha = 1/4`

### Result
The quarter factor is not arbitrary once the local tile count is required to reproduce the globally derived horizon saturation law.

### Meaning
This is not quite a pure from-`P0` derivation, but it is stronger than just quoting Bekenstein-Hawking.

The factor `1/4` is fixed by self-consistency between:

- Bridge-cell bookkeeping,
- update energy per cell,
- and the gravitational horizon law.

---

## Part IX. Why The Cycle Time Should Be `2 pi R / c`

### Claim
The correct horizon update time is a full phase-closure time, not the one-way radial crossing time `R/c`.

### 1. Why `R/c` overcounts
If you take

`tau = R/c`

then

`epsilon = hbar / tau = hbar c / R`

and with the same count

`N = A / (4 l_P^2)`

you obtain

`E = pi c^4 R / G`

which overshoots the desired horizon law by a factor `2 pi`.

So the one-way radial travel time is too short to represent one independent horizon update.

### 2. Boundary degrees are phase registers, not radial bullets
A horizon degree of freedom is not a particle shot once across a radius. It is a phase register living on a compact causal boundary. A genuine update means returning the register to phase closure.

Phase closure requires a full `2 pi` winding, not a single `1`-radian advance and not a one-way radial traverse.

### 3. Geometric closure argument
The sphere has compact angular directions. The lowest nontrivial closed phase circuit on a boundary of size `R` has characteristic length

`L_cycle = 2 pi R`

So the natural minimal closed update time is

`tau = L_cycle / c = 2 pi R / c`

### 4. Uncertainty/action argument
The horizon update energy here is not being assigned as the eigenvalue `hbar omega` of a standard cavity oscillator. It is being assigned as the minimum energy cost of one distinguishable causal update over duration `tau`.

That cost is uncertainty/action-limited:

`epsilon tau ~ hbar`

so

`epsilon ~ hbar / tau`

With

`tau = 2 pi R / c`

this gives

`epsilon = hbar c / (2 pi R)`

which is exactly the value needed for consistency with the global horizon law.

### Result
The `2 pi R / c` factor is the physically correct full phase-closure time for one horizon update register.

---

## Part X. Re-deriving The Horizon Law Cleanly

Now combine the pieces.

### 1. Bridge spatial face
`l_P^2 = cB = hbar G / c^3`

### 2. Horizon cell count
`N = A / (4 l_P^2) = pi R^2 / l_P^2`

### 3. Closed update time
`tau = 2 pi R / c`

### 4. Update energy per cell
`epsilon = hbar / tau = hbar c / (2 pi R)`

### 5. Total energy
`E = N epsilon`

`E = (pi R^2 / l_P^2)(hbar c / 2 pi R)`

`E = hbar c R / (2 l_P^2)`

Insert

`l_P^2 = hbar G / c^3`

to get

`E = c^4 R / 2G`

### 6. Density
With

`V = 4 pi R^3 / 3`

we get

`rho = E / V = 3 c^4 / (8 pi G R^2)`

and for

`R = c/H`

`rho = 3 c^2 H^2 / (8 pi G)`

### Result
The entire horizon chain closes once:

- the Bridge Constant fixes the tile,
- causal boundary kinematics force area counting,
- gravitational horizon saturation fixes the quarter factor,
- and phase closure fixes the cycle time.

---

## Part XI. What Feels Stronger Now

After pushing these gaps, the theory looks tighter in four specific ways.

### 1. Gravity branch
The theory does not need to say vaguely "gravity is bookkeeping." It can say:

The only universal long-range cone-modifying field compatible with the causal primitive is a massless symmetric rank-2 response to stress-energy.

### 2. Area branch
The horizon count is not mystical holography. It is a transverse null-boundary count.

### 3. Quarter factor
The `1/4` factor is fixed by consistency, not merely borrowed.

### 4. Cycle time
The `2 pi` enters because a horizon update is a closed phase event, not a one-way radial crossing.

---

## Part XII. Remaining Fragile Spots

Even going hard, a few places still deserve honesty labels.

### 1. Spin-2 closure
The full theorem-level derivation from causal admissibility to Fierz-Pauli gauge structure is still sketched rather than fully proved here.

### 2. Quarter factor metaphysics
The consistency derivation is strong, but it is still a consistency fix rather than a pure theorem from `P0` alone.

### 3. Cycle-time interpretation
The phase-closure argument is physically coherent, but it still needs sharpening if one wants a more formal spectral proof on the horizon screen.

---

## Final Compression

The hard-gap closure attempt says:

- the causal primitive forces Lorentzian structure,
- universal modification of that structure cannot be scalar or vector and is driven toward massless spin-2,
- horizons are null boundaries whose independent channels are transverse and therefore area-counted,
- the Bridge Constant gives the minimum update tile,
- gravitational saturation fixes the `1/4`,
- phase closure fixes `2 pi R / c`,
- and the horizon energy law follows.

That is the most aggressive closure of the remaining structure without pretending every theorem is already sealed.
