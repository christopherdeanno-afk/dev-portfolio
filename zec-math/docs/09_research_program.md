# 09 — Research Program

This file turns ZEC into a sequence of problems that can be solved or fail.

# Phase I — Pure algebra

## P1. Define the history monoid

Specify what counts as a primitive history and what operation corresponds to disconnected composition.

Deliverable:

\[
\mathcal M=(\text{Histories},\oplus,0).
\]

## P2. Define the involution

Specify exactly what \(\Theta\) reverses.

Candidates:

- time orientation only,
- spacetime orientation,
- CPT,
- a larger ontic orientation containing CPT as an emergent restriction.

Require

\[
\Theta^2=1.
\]

## P3. Construct the group completion

\[
A=K(\mathcal M).
\]

Compute

\[
\mathfrak Z=A/(1+\Theta)A.
\]

## P4. Compute Tate obstructions

\[
\widehat H^0(C_2,A)
=
\ker(1-\Theta)/\operatorname{im}(1+\Theta),
\]

\[
\widehat H^{-1}(C_2,A)
=
\ker(1+\Theta)/\operatorname{im}(1-\Theta).
\]

Determine what fixed points and torsion sectors exist.

# Phase II — Geometric realization

## P5. Choose a physical structure type

Start with progressively richer models:

1. oriented compact 4-manifolds as a toy;
2. spin 4-manifolds;
3. manifolds with gauge-bundle decoration;
4. manifolds with time orientation and asymptotic/boundary data;
5. a framework capable of representing physically realistic Lorentzian cosmologies.

## P6. Compute decorated bordism groups

Determine

\[
\Omega_4^{\mathcal S}
\]

and the induced \(\Theta\)-action.

Then calculate

\[
\widehat H^0(C_2,\Omega_4^{\mathcal S}).
\]

This is currently the highest-value mathematical target.

# Phase III — Dynamics

## P7. Build a relational-time constrained model

Avoid external physical time.

Construct a single constraint system with branch-local clocks such that

\[
t_-=-t_+
\]

in the joint representation while both branches satisfy forward local equations.

## P8. Couple exactness to dynamics

The global exactness condition must constrain more than topology. Explore whether it restricts:

- allowed boundary data,
- parity assignments,
- action phases,
- gauge sectors,
- conserved charges,
- quantum states.

# Phase IV — Quantum structure

## P9. Quantize the constraint

A schematic doubled quantum constraint would be

\[
(\hat H_+-\hat H_-)\Psi=0.
\]

But this must not simply be asserted. Determine the Hilbert-space structure, physical inner product, branch decomposition, and whether \(\Theta\) is unitary, antiunitary, or more general.

## P10. Study entanglement versus ontic cancellation

A pair state may have strong inter-branch correlations while no causal signal is possible between branches.

Questions:

- Does global purity correspond to local mixedness?
- Is the mirror partner determined uniquely?
- Does tracing out one branch imitate thermality?
- Can exactness impose a unique global state?

These are speculative until a quantum model is defined.

# Phase V — Selection rules and phenomenology

## P11. Derive, do not choose, interface parity

Determine which fields are Theta-even and Theta-odd from the underlying structure.

## P12. Compare with known cosmologies

A viable model must distinguish itself from existing CPT-symmetric/Janus constructions.

## P13. Find a hard failure condition

The project needs at least one statement of the form:

> If observation/theory establishes X, this version of ZEC is false.

Without such conditions the framework remains metaphysical rather than physical.

# Phase VI — Ontology audit

At every pass ask:

- Did we accidentally introduce an external time?
- Did we turn zero into a physical substrate?
- Did we smuggle in a law “before laws”?
- Did we confuse formal inverse with physical opposite?
- Did we identify vanishing of one quantity with total ontological nullity?
- Did we assume a master space containing branches?
- Did we make cancellation true only because of a definition?

The project should reject any construction that answers yes without explicit justification.

# Pass-02 additions

## P14. Lift the residual from groups to spectra

Choose a physically meaningful \(C_2\)-spectrum \(X_{\rm phys}\) and compute or constrain

\[
X_{\rm phys}^{tC_2}.
\]

Distinguish:

- elementwise Tate-triviality of the actual total history/charge class;
- strong Tate-triviality \(X_{\rm phys}^{tC_2}\simeq0\).

Do not demand the stronger statement unless physics justifies it.

## P15. Exploit the 2-primary theorem

Because pure \(C_2\) Tate residuals are killed by two, search specifically for integral/discrete structures:

- parity-valued anomaly data,
- Stiefel–Whitney/Pin information,
- Real/KR classes,
- torsion bordism sectors,
- integral charge lattices,
- mod-2 index data.

A model formulated only over ordinary complex vector spaces will miss the obstruction.

## P16. Develop the modular tower

Given a candidate global state/algebra pair \((\mathcal A_U,\Omega)\), determine whether the identification

\[
\mathcal A_{\Theta U}=\mathcal A_U'
\]

has physical justification.

If so, study

\[
K_\Omega=-\ln\Delta,
\qquad
JK_\Omega J=-K_\Omega.
\]

Determine when modular flow is geometric or can define branch-local physical time.

## P17. Construct the Tate-to-modular bridge

Seek a natural functor/index assignment inducing

\[
\widehat H^0(C_2,A_{\rm ontic})
\to
\mathbb Z_2
\]

or preferably a spectrum-level Real index map.

Required properties:

1. equivariance under \(\Theta/J\);
2. additivity;
3. norm pairs map to trivial index;
4. ontic equivalences preserve the index;
5. fixed residual sectors map to protected zero-mode parity, if such a statement is true.

Failure to construct such a map is informative: it would show the two mod-2 structures are merely analogous.

## P18. Compute a nontrivial toy coefficient spectrum

Move beyond \(H\mathbb Z\). Candidate order:

1. a small Real/KR toy model;
2. a spin/Pin bordism toy with explicit \(C_2\) action;
3. a decorated finite QFT/topological model;
4. only then a cosmological field-theory model.

# Pass-03 results and next actions

## P19. Classical Lorentzian mirror — completed conditionally

For an orientation/time-reflecting isometry and the defined
Einstein--Maxwell transformation, Pass 03 established local field-equation,
stress-tensor, ADM, and causal covariance. This is recorded in
`docs/pass03/00_scope_and_conventions.md` through
`docs/pass03/05_cosmological_and_junction_toys.md`.

The result is deliberately conditional on the isometry and the branch data. It
does not choose \(\Theta\) for the quantum Standard Model or establish a ZEC
residual condition.

## P20. Build a restricted physical history category

Specify a category of globally hyperbolic spin Lorentzian four-manifolds with
\(U(1)\) bundles, field/boundary data, and a CPT/Real mirror operation. State
the composition operation and identify the integral/equivariant object on
which the \(C_2\) action genuinely lives.

## P21. Compute an actual obstruction before broadening the theory

Start with one candidate: bundle torsion, a theta/anomaly phase, an
orientation-sensitive boundary charge, or a spin/pin bordism invariant. Compute
its mirror action and Tate groups. A required nonzero class is a falsification
of strong ZEC for that category.

## P22. Restrict the modular bridge to a geometric toy model

Use a wedge/vacuum algebraic-QFT setting with geometric modular flow, then add
a physically defined integral invariant. Do not generalize to cosmology until
an additive/natural map to Real Fredholm data is actually available.

# Pass-04 result and next action

## P23. Torsion-flux residual — completed conditionally

The restricted \(U(1)\) Chern-class target on
\(\mathbb R\times\mathbb{RP}^3\) has a nonzero self-mirror
\(\widehat H^0\cong\mathbb Z_2\) class. It is a necessary obstruction if the
residual map is physically additive/equivariant. See `docs/pass04/`.

## P24. Add charged spinors and a CPT/Real structure

Replace bare Maxwell bundle data with a spinor-coupled gauge category. Track
the \(-1\) holonomy in the Dirac operator, its boundary conditions, and any
Real/Fredholm or eta-invariant data. This is the most direct route to test
whether the torsion Tate class has physical force.
