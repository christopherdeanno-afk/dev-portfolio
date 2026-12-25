# Adaptive Interface Synthesis

An evidence-driven "wrapper factory" for command-line programs. You supply an
existing trusted CLI program; the system preserves the original untouched,
discovers and verifies its operational surface, builds a canonical capability
model, synthesizes an adapter, and generates a functional Tk GUI wrapper around
the unchanged target — packaged as a deterministic customer ZIP.

The generated wrapper contains only what the customer needs: the authorized
original program, its capability model, the selected rules, the generated
adapter, a schema-driven Tkinter GUI runtime, launchers, and verification
receipts.

## Status

**Pass 12 — real GUI validation complete** (`0.12.0.dev12`).

Four generated customer GUIs (static chardetect, hierarchical semver,
dependency-bearing CairoSVG, and an internal cancellation fixture) were
operationally exercised under real Tk event loops on isolated Xvfb displays:
launch, render, input validation, required-field focus, preview/execution argv
identity, live execution, cancellation/process cleanup, preset round-trips,
screenshots, and relaunch from extracted customer ZIPs.

Release remains **BLOCKED** — Linux only, trusted targets only, no hostile
sandbox, no dependency bundling, no accessibility compliance claim, and no
real-desktop (GNOME) visual-fidelity claim. See `KNOWN_LIMITATIONS.md`,
`SUPPORT_MATRIX.md`, and `SYSTEM_BOUNDARIES.md` for the exact verified boundary.

## Tech Stack

- Python ≥ 3.10 — standard library only (no runtime dependencies)
- Generated GUIs: Tkinter / ttk (schema-driven, single reusable runtime)
- Packaging: setuptools (`pyproject.toml`); deterministic customer ZIP output
- Tests: `unittest` suites under `26_TESTS/`

## Install

```bash
pip install .
```

This provides the `ais` command (`adaptive_interface_synthesis.cli:main`).

## Usage

```bash
# Generate a wrapper around one supported Python argparse source file
ais synthesize path/to/program.py --output out/

# Generate a reusable GUI wrapper around a trusted Python project directory or ZIP
ais synthesize-project path/to/project --output out/ \
    [--entry-point NAME] [--probe-help] [--auto-probe]

# Bounded black-box behavioral challenger (disabled by default; writes an evidence report)
ais behavioral-discover path/to/project --output report.json

# Experimental (non-promoted) wrapper preview from behavioral evidence
ais behavioral-preview path/to/project --output out/

# Restricted behavioral wrapper, requires an accepted promotion decision
ais behavioral-build-accepted path/to/project --output out/ \
    --discovery-report report.json --promotion-decision decision.json

# Internal rule-evolution engines over a fixture corpus manifest
ais evolve           --corpus corpus.json --registry reg.json --report report.json
ais evolve-composite --corpus corpus.json --registry reg.json --report report.json
```

The produced `*-adaptive-wrapper` package launches with `./START_APPLICATION`
(or `application/launchers/run_gui.py`). `--probe-help`, `--auto-probe`, and
verification options explicitly authorize bounded target execution — they are
not a sandbox.

## Layout

- `src/adaptive_interface_synthesis/` — implementation package (synthesis
  pipeline, discovery, capability model, adapter synthesis, execution
  supervisor, GUI contract/runtime templates, packaging, verification,
  `behavioral_discovery/` challenger)
- `tools/` — development campaigns, test matrices, and the project gate
- `26_TESTS/` — retained regression suites and fixtures
- `27_FIXTURE_PROGRAMS/` — small CLI projects used by the test suites
- `12_CAPABILITY_MODEL/`, `01_INTAKE/`, `15_ADAPTIVE_GUI_RUNTIME/`,
  `36_RELEASE_ENGINEERING/`, `37_PLUGIN_AND_EXPANSION_SYSTEM/` — JSON schemas
  and registry/state assets the pipelines and tools read or write under a
  project root

## Tests

```bash
python -m unittest discover -s 26_TESTS -t .
```

The self-contained suites (e.g. `test_pass01`, `test_pass03`, `test_pass06`,
`test_pass07` — ~75 tests) run the full intake → model → adapter → package →
verify pipeline in temporary directories and pass cleanly. Some later-pass
suites assert against retained evidence/regression ledgers from the original
development workspace and are not runnable from source alone.
