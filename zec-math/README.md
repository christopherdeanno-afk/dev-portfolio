# Zero-Excitation Cosmology (ZEC)

A speculative mathematical model-building project exploring a single question:

> Could the universe contain enormous local structure while its complete
> ontological total belongs to a fundamental zero class?

ZEC is the proposal that a mirror-paired totality — "everything plus its
opposite" — can be nontrivial locally yet exactly null globally. Here `0` is
**not** a quantum vacuum, empty spacetime, an empty manifold, or zero energy;
it is a mathematical neutral/null class representing the proposed absence of a
global ontic residual. Nothing in this repository claims that ZEC is
established physics.

## The idea, slightly more formally

The naive slogan `+X − X = 0` is upgraded to a precise question: does the
physically meaningful global data form a `C₂`-equivariant object whose
mirror-invariant content is exhausted by norm-paired content?

Let `Θ² = 1` be the mirror involution on an integral history/charge module
`A`, and define

```
N = 1 + Θ,      D = 1 − Θ      (so DN = ND = 0)
```

The first obstruction to "everything cancels" is the zeroth Tate cohomology

```
Ĥ⁰(C₂, A) = ker(1 − Θ) / im(1 + Θ)
```

A mirror-invariant totality is **norm-exact** when `R = N(U) = U + ΘU` —
actual pair-generation, not mere symmetry. At the stable level the candidate
strong ZEC condition is

```
X_phys^(tC₂) ≃ 0
```

where `X^(tC₂)` is the Tate spectrum (cofiber of the norm map). Because
classical Tate residuals are 2-primary, any nontrivial ZEC residue must live in
integral/discrete/topological/Real structure — not rational, real, or complex
linear amplitudes. A second, independent route uses Tomita–Takesaki modular
theory: under the hypothesis `A_{ΘU} := A_U′`, the modular generator
`K = −ln Δ` satisfies `JKJ = −K` and `KΩ = 0`, reproducing the same
difference-generator structure.

The current frontier (pass 04): a flat `Z₂` `U(1)` bundle on
`ℝ × ℝP³` is shown to be a self-mirror, non-norm-exact class — the first
conditional physical residual calculation.

## Repository layout

- `docs/` — the main research content: numbered notes through four passes
  - `docs/00`–`11` — algebraic core: ontology contract, involution algebra,
    norm/difference/Tate obstruction, bordism realization, doubled dynamics,
    toy cosmology, observables, open problems
  - `docs/12`–`19` — operator-algebra tower: Tomita mirror, Tate spectrum,
    modular/Tate bridge, foundational narrative + audit
  - `docs/pass03/` — classical Lorentzian branch: Einstein–Maxwell mirror,
    ADM/causality/Green functions, falsification conditions
  - `docs/pass04/` — spin/`U(1)` residual target and the `ℝP³` torsion-flux
    Tate calculation
- `formal/` — standalone LaTeX theorem sheets (`zec_axioms`, `zec_pass02`,
  `zec_pass03`, `zec_pass04`) plus `zec_core.tex`, a longer manuscript skeleton
- `code/` — Python/SymPy executable checks backing the algebra (orbit models,
  rank-1 Tate examples, doubled Hamiltonian toy, modular mirror, classical
  Einstein–Maxwell checks, `ℝP³` torsion-flux obstruction) with a combined
  test runner in `code/test_zec.py`
- `references/bibliography.md` — source map and novelty cautions
- `research_log/` — dated development log

A suggested starting order: `docs/00_ontology_contract.md` →
`docs/02_norm_difference_tate.md` → `docs/13_tate_spectrum_residual.md` →
`docs/12_modular_mirror_operator_algebra.md` → `docs/16_pass02_synthesis.md`
→ `docs/pass03/09_pass03_synthesis.md` → `docs/pass04/02_pass04_synthesis.md`.

## Building the LaTeX

Each file in `formal/` is a self-contained `article` using only standard
packages (`amsmath`, `amssymb`, `amsthm`, `mathtools`, `geometry`):

```bash
cd formal
pdflatex zec_axioms.tex      # or zec_core / zec_pass02 / zec_pass03 / zec_pass04
```

## Running the checks

Requires Python ≥ 3.10 and SymPy (`pip install -r requirements.txt`):

```bash
python3 code/test_zec.py               # combined consistency tests
python3 code/toy_dynamics.py
python3 code/tate_pass02.py
python3 code/modular_mirror.py
python3 code/pass03_classical_checks.py
python3 code/pass04_torsion_flux.py
```
