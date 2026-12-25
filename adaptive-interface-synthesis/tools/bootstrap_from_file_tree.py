#!/usr/bin/env python3
"""Create a truthful Russian Doll scaffold from a supplied visual file tree.

This is a one-time bootstrapper.  It creates only the paths explicitly named
in the supplied tree, preserves the tree as source evidence, and labels every
created placeholder as SCAFFOLD_ONLY.  It never treats a planned path as an
implemented feature.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
from typing import Any


TREE_LINE = re.compile(r"^(?P<prefix>(?:(?:│   )|(?:    ))*)(?:├──|└──) (?P<name>.+)$")
AUTO_PURPOSE = "NEEDS_AUTHORED_PURPOSE_BEFORE_IMPLEMENTATION_OR_RELEASE"

TOP_LEVEL_PURPOSES = {
    "00_PROJECT_CONTROL": "Machine-readable project identity, current truth, scope boundaries, decisions, requirements, claim register, and operational checklists.",
    "01_INTAKE": "Fail-closed program intake queue, receipts, hashes, policies, and explicit disposition records.",
    "02_QUARANTINE_AND_IMMUTABLE_ORIGINALS": "Isolation, immutable-original preservation, safe-copy handling, corruption reports, and chain-of-custody records.",
    "03_ANALYSIS_WORKSPACES": "Per-job isolated analysis workspaces, working copies, mutation/probe stages, evidence, reports, exports, and retained failures.",
    "04_PROGRAM_IDENTIFICATION": "Read-only identification of language, application shape, entrypoints, dependencies, runtime needs, and project boundaries.",
    "05_DISCOVERY_ENGINE": "Static and controlled dynamic discovery of observable program behavior, inputs, outputs, side effects, uncertainty, and conflicts.",
    "06_FACT_SYSTEM": "Provenance-aware observed, inferred, verified, contradicted, restricted, and unknown fact records.",
    "07_IF_THEN_RULE_GENERATOR": "Bounded generation of candidate if/then interaction and GUI-control rules from recorded facts.",
    "08_RULE_MUTATION_ENGINE": "Evidence-driven candidate-rule mutation, lineage, replay, rollback, comparison, fitness, and reporting.",
    "09_RULE_VALIDATION_AND_SELECTION": "Validation, conflict handling, scoring, status, and bounded selection of candidate interaction rules.",
    "10_PROBING_ENGINE": "Controlled probes, isolation, capture, timeout/resource controls, repeatability checks, and retained observations.",
    "11_ORACLE_AND_VERIFICATION_ENGINE": "Expected-behavior construction, actual-behavior capture, comparison, regression generation, and reproducibility checks.",
    "12_CAPABILITY_MODEL": "Versioned capability-model construction, validation, merging, conflict resolution, and model-diff reporting.",
    "13_ADAPTER_SYNTHESIS": "Bounded adapter planning and generation for invocation, inputs, outputs, lifecycle, errors, and verification.",
    "14_EXECUTION_SUPERVISOR": "Process execution, concurrency, streams, temporary resources, progress, cancellation, timeout, and shutdown control.",
    "15_ADAPTIVE_GUI_RUNTIME": "Runtime GUI model, rendering, live mutation preview, validation, commit/rollback, and GUI evidence boundaries.",
    "16_COMPONENT_REGISTRY": "Versioned registry of controls, renderers, layouts, adapters, and their contracts.",
    "17_LAYOUT_SYNTHESIS": "Evidence-constrained layout generation, selection, validation, preview, and rollback.",
    "18_OUTPUT_INTERPRETATION": "Bounded interpretation and presentation of program output without inventing semantics.",
    "19_FRAMEWORK_SUPPORT": "Explicit framework-specific support records, adapters, limits, and evidence.",
    "20_OPERATING_SYSTEM_SUPPORT": "Explicit operating-system and environment compatibility records, not assumed portability.",
    "21_SAFETY_AND_TRUST_BOUNDARIES": "Fail-closed safety constraints, trust decisions, permissions, secret handling, and escalation boundaries.",
    "22_DIAGNOSTICS_AND_OBSERVABILITY": "Logs, telemetry, traces, diagnostics, health signals, and operator-facing observability.",
    "23_EVIDENCE_AND_AUDIT": "Evidence retention, manifests, audit records, provenance, verification receipts, and evidence export.",
    "24_PACKAGING_AND_EXPORT": "Customer-safe package construction, export manifests, reproducibility records, and distribution boundaries.",
    "25_CUSTOMER_DELIVERABLE_TEMPLATE": "Template boundary for customer-facing deliverables; internal methods and raw evidence must remain excluded unless explicitly approved.",
    "26_TESTS": "Project tests, test contracts, regressions, fixtures, and test-result reporting.",
    "27_FIXTURE_PROGRAMS": "Trusted fixture programs used only for defined test and evidence purposes.",
    "28_EXPERIMENTS": "Explicitly bounded experiments with hypotheses, stop conditions, retained outcomes, and no automatic capability promotion.",
    "29_DATASETS_AND_CORPORA": "Versioned datasets and corpora with source, license, retention, and use-boundary records.",
    "30_BENCHMARKS": "Repeatable performance, correctness, and usability benchmark definitions and results.",
    "31_RECOVERY_AND_ROLLBACK": "Recovery points, rollback procedures, incident preservation, and known-good restoration records.",
    "32_DEVELOPER_TOOLS": "Developer-only tooling for scaffolding, inspection, verification, and controlled authoring.",
    "33_AUTOMATION": "Automated workflows that must preserve inputs, outputs, limits, logs, and fail-closed behavior.",
    "34_DOCUMENTATION": "Human and machine-readable documentation sources, templates, and publication boundaries.",
    "35_REPORTS": "Derived reports that summarize evidence but never replace retained source evidence.",
    "36_RELEASE_ENGINEERING": "Release gates, package verification, reproducibility, signing, and customer-release decisions.",
    "37_PLUGIN_AND_EXPANSION_SYSTEM": "Optional extension mechanisms with explicit compatibility, isolation, and trust contracts.",
    "38_INTERNAL_PRIVATE_DEVELOPMENT": "Private development material that is never customer-shippable by default.",
    "39_ARCHIVE": "Retained historical material; archival status does not erase evidence or change current truth.",
    "40_FUTURE_RESEARCH": "Uncommitted research ideas and future directions; none are implemented or promised.",
}


def _title(path: str) -> str:
    if path == ".":
        return "Adaptive Interface Synthesis"
    return " ".join(part.replace("_", " ").replace("-", " ").title() for part in Path(path).parts)


def _class_for(path: str) -> str:
    if path == ".":
        return "A"
    depth = len(Path(path).parts)
    if depth == 1:
        return "B"
    if depth <= 3:
        return "C"
    return "D"


def _validate_relative(path: Path) -> None:
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"unsafe path in file tree: {path}")


def parse_visual_tree(tree_path: Path) -> tuple[str, list[tuple[Path, bool]]]:
    lines = tree_path.read_text(encoding="utf-8").splitlines()
    root_name = next((line.strip()[:-1] for line in lines if line.strip().endswith("/") and "──" not in line), None)
    if not root_name:
        raise ValueError("tree does not begin with a root directory ending in '/'")
    _validate_relative(Path(root_name))
    nodes: list[tuple[Path, bool]] = []
    stack: dict[int, Path] = {}
    for line in lines:
        match = TREE_LINE.match(line)
        if not match:
            continue
        prefix, raw_name = match.group("prefix"), match.group("name").strip()
        depth = len(prefix) // 4
        is_directory = raw_name.endswith("/")
        name = raw_name[:-1] if is_directory else raw_name
        if not name:
            raise ValueError(f"empty tree node: {line!r}")
        _validate_relative(Path(name))
        parent = Path(".") if depth == 0 else stack.get(depth - 1)
        if parent is None:
            raise ValueError(f"tree indentation has no parent: {line!r}")
        relative = parent / name
        _validate_relative(relative)
        nodes.append((relative, is_directory))
        if is_directory:
            stack[depth] = relative
            for key in list(stack):
                if key > depth:
                    del stack[key]
    return root_name, nodes


def _write_json(path: Path, value: dict[str, Any], overwrite_scaffold: bool = False) -> None:
    if path.exists() and not overwrite_scaffold:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _placeholder(path: Path, relative: Path) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".json":
        _write_json(path, {
            "schema_version": 1,
            "status": "SCAFFOLD_ONLY_NOT_IMPLEMENTED",
            "planned_path": relative.as_posix(),
            "truth": "This placeholder exists because the supplied file tree declared it. No schema or behavior is implemented yet.",
        }, overwrite_scaffold=True)
    elif path.suffix == ".jsonl":
        path.write_text(json.dumps({
            "status": "SCAFFOLD_ONLY_NOT_IMPLEMENTED",
            "planned_path": relative.as_posix(),
            "truth": "Placeholder record; no events have occurred.",
        }) + "\n", encoding="utf-8")
    elif path.suffix == ".md":
        path.write_text(
            f"# Planned File — {relative.name}\n\n"
            "STATUS: SCAFFOLD_ONLY / NOT_IMPLEMENTED\n\n"
            f"This file was created from the supplied structural proposal at `{relative.as_posix()}`. "
            "It does not establish a capability, schema, test result, safety property, or release claim.\n",
            encoding="utf-8",
        )
    elif path.name == "VERSION":
        path.write_text("0.0.0-scaffold\n", encoding="utf-8")
    else:
        path.write_text(
            "SCAFFOLD_ONLY_NOT_IMPLEMENTED\n"
            f"Planned path: {relative.as_posix()}\n",
            encoding="utf-8",
        )


def _root_documents(root: Path, tree_source_name: str) -> dict[str, str]:
    inferred = (
        "The supplied file tree suggests a system that receives programs, preserves originals, "
        "discovers behavior, records facts, proposes and validates bounded rules/mutations, and "
        "may synthesize an adaptive GUI and adapter. This is an inference from names in the tree, "
        "not an approved or verified product definition."
    )
    return {
        "PROJECT_TRUTH.md": f"""# Project Truth\n\n## Current State\n\n**STRUCTURE_SCAFFOLDED / IMPLEMENTATION_NOT_STARTED / NO_CAPABILITY_VERIFIED / RELEASE_BLOCKED**\n\nThe only source evidence at initialization is `{tree_source_name}`. It defines a proposed directory and file structure. It is not implementation evidence. No input program has been accepted, analyzed, executed, mutated, adapted, rendered, verified, packaged, or released.\n\n## Verified Claims\n\n- The declared structural tree has been created.\n- Russian Doll recovery documentation, a truth register, and a scaffold gate are installed.\n\n## Not Verified\n\n- The intended product behavior.\n- Safe intake, discovery, probing, mutation, rule generation, adapter synthesis, GUI generation, or any runtime behavior.\n- Offline operation, zero configuration, customer value, security, portability, or release readiness.\n\n## Truth Rule\n\nA planned path, document, schema placeholder, passing syntax check, or generated file never creates a product claim. A claim becomes verified only when its retained evidence, exact boundary, test/oracle, and audit trail say so.\n""",
        "PROJECT_VISION.md": f"""# Proposed Project Vision\n\n## Status\n\n**UNCONFIRMED DESIGN INFERENCE — REQUIRES OWNER CONFIRMATION**\n\n{inferred}\n\n## Non-Negotiable Design Intent Inferred from the Tree\n\n- Preserve immutable originals and a chain of custody before working on a program.\n- Separate observed facts from inferences, verified facts, contradictions, restrictions, and unknowns.\n- Run only bounded, controlled probes; retain failures and stop conditions.\n- Generate candidate rules and GUI changes as provisional artifacts, never as self-justifying truth.\n- Use independent oracle/verification evidence before a rule, adapter, capability model, or GUI behavior is accepted.\n- Make unsafe, ambiguous, unsupported, or unverified cases visible rather than guessing.\n\nThis document is a starting hypothesis, not a marketing promise.\n""",
        "SYSTEM_BOUNDARIES.md": """# System Boundaries\n\n## Implemented Boundary\n\nNothing beyond scaffold and documentation automation is implemented.\n\n## Proposed Boundary\n\nThe project may eventually analyze trusted or quarantined programs and generate bounded adapters and adaptive GUI models. It must not execute untrusted input, mutate originals, infer permissions, expose secrets, perform network actions, or produce customer deliverables without explicit evidence-backed contracts.\n\n## Boundary Rule\n\nWhen a behavior is not explicitly supported and evidenced, the system must report the uncertainty and stop or request review.\n""",
        "CURRENT_STATUS.md": """# Current Status\n\nSTATE: STRUCTURE_SCAFFOLDED\n\nDONE: The proposed path structure, initial machine-readable controls, Russian Doll recovery system, and truth-first documentation baseline exist.\n\nNOT DONE: Product definition confirmation; source code; executable intake; discovery; probing; rules; GUI runtime; tests; evidence; packaging; release.\n\nNEXT ACTION: Owner confirms or corrects the proposed vision before implementation begins.\n""",
        "ACCEPTANCE_CRITERIA.md": """# Acceptance Criteria\n\nNo product-level acceptance criterion is approved yet.\n\nBefore the first implementation pass can close, it must define one narrow user-visible behavior, its safety boundary, accepted inputs, rejected inputs, expected output, test/oracle, retained evidence location, and explicit non-claims.\n""",
        "ROADMAP.md": """# Roadmap\n\n1. Confirm the actual product thesis and first bounded vertical slice.\n2. Define intake safety and immutable-original behavior before running anything.\n3. Implement one read-only identification/discovery path with retained evidence.\n4. Add controlled probing only after its safety contract and stop conditions exist.\n5. Add rule, adapter, and GUI behavior only when each step has separate verification.\n\nThis is a sequence, not a claim that the later stages are already feasible.\n""",
        "SUPPORT_MATRIX.md": """# Support Matrix\n\n| Area | Current status | Evidence |\n| --- | --- | --- |\n| Structure recovery | Scaffolded | Russian Doll verification |\n| Program intake | Not implemented | None |\n| Program execution | Not implemented | None |\n| Discovery | Not implemented | None |\n| Rule mutation | Not implemented | None |\n| Adaptive GUI runtime | Not implemented | None |\n| Customer package | Not implemented | None |\n\nNo blank cell may be interpreted as supported.\n""",
        "KNOWN_LIMITATIONS.md": """# Known Limitations\n\n- This is a file-tree scaffold, not an application.\n- The project purpose is inferred from the structure and awaits confirmation.\n- No sandbox, quarantine, execution control, GUI, adapter, or verification engine exists yet.\n- No claim may be made from a directory name, placeholder, or planned architecture.\n""",
        "OFFLINE_OPERATION_POLICY.md": """# Offline Operation Policy\n\nCurrent truth: offline operation is a proposed requirement, not a verified capability.\n\nFuture implementation must make every network requirement explicit, default to no network action, record attempted network behavior, and fail closed if an offline contract cannot be honored.\n""",
        "ZERO_CONFIGURATION_DEFINITION.md": """# Zero-Configuration Definition\n\nCurrent truth: zero configuration is not implemented.\n\nIt may only be claimed when a defined supported program shape can be processed with documented defaults, no hidden network dependency, no guessed credentials, no manual internal-state repair, and a retained result report.\n""",
        "FAIL_CLOSED_POLICY.md": """# Fail-Closed Policy\n\nUnknown, ambiguous, unsafe, oversized, duplicate, malformed, unsupported, or unverified inputs must be classified and retained with a reason. They must not be silently executed, mutated, accepted, or represented as a successful result.\n""",
        "CUSTOMER_PACKAGE_BOUNDARY.md": """# Customer Package Boundary\n\nNothing is customer-shippable yet.\n\nCustomer releases must exclude private development material, original programs unless explicitly authorized, raw evidence unless explicitly included, secrets, internal prompts, mutation lineage, and Russian Doll development machinery.\n""",
        "INTERNAL_MATERIAL_DO_NOT_SHIP.md": """# Internal Material — Do Not Ship\n\nThis entire scaffold is internal development material by default.\n\nDo not ship the Russian Doll system, internal project-control records, raw program originals, evidence vault pointers, experiments, private datasets, or developer-only tooling in a customer package without an explicit packaging decision and audit.\n""",
    }


def _purpose_for(path: str) -> str:
    if path == ".":
        return "Global recovery and truth authority for Adaptive Interface Synthesis. At scaffold time, it records a proposed structure only; no product capability is verified."
    if path == "tools":
        return "Russian Doll recovery, truth-checking, and documentation-automation tools added transparently to make the declared project recoverable from zero context. These are development infrastructure, not product implementation."
    first = Path(path).parts[0]
    if path == first:
        return TOP_LEVEL_PURPOSES.get(first, AUTO_PURPOSE)
    return (
        f"Planned `{Path(path).name}` scope inside `{Path(path).parent.as_posix()}`. "
        "It is structurally declared by the original file tree only; no behavior, interface, evidence, or capability exists here yet."
    )


def _config(project_name: str, directories: list[Path]) -> dict[str, Any]:
    # Normalize by serialized relative path, not merely Path identity.  The
    # tree parser can represent the root through more than one equivalent
    # Path construction; Russian Doll requires a single root record.
    normalized = {item.as_posix(): item for item in [Path("."), *directories]}
    paths = [normalized[name] for name in sorted(normalized, key=lambda name: (len(Path(name).parts), name))]
    return {
        "schema_version": 1,
        "project_name": project_name,
        "system_version": "1.0.0",
        "policy": {
            "finish_me_status": "SCAFFOLD_ONLY_IMPLEMENTATION_NOT_STARTED",
            "finish_me_alert": "STRUCTURE EXISTS; IMPLEMENTATION, SAFETY, PRODUCT BEHAVIOR, AND RELEASE CLAIMS DO NOT. READ PROJECT_TRUTH.md BEFORE CHANGING ANYTHING.",
            "update_rule": "Every meaningful change must update its evidence and truth records, then pass Russian Doll refresh, verify, semantic-navigation check, and project gate.",
            "truth_philosophy": [
                "State what was done, what was not done, what is unfinished, and what evidence supports each claim.",
                "A planned file, directory, schema, generated artifact, or passing syntax check is not a verified capability.",
                "Separate observed facts, inferences, verified claims, contradictions, restrictions, and unknowns.",
                "Retain failed attempts and their diagnosis; do not rewrite history into a pass.",
                "Unsupported or unsafe behavior must be explicit and fail closed rather than guessed.",
                "Any human or machine entering any managed folder must be able to recover local role, truth, evidence, blockers, and next action from zero context."
            ],
        },
        "tree": {
            "max_depth": 4,
            "ignore_names": [".git", ".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "node_modules", "target", "build", "dist", ".cache", ".evidence-work", ".vault-staging"],
        },
        "propagation": {
            "digest_exclude_globs": ["START_HERE.md", "FILE_TREE.md", "FILE_TREE.txt", "PROPAGATION_MANIFEST.md", "00_PROJECT_CONTROL/project_gate_latest.json", ".evidence-work/**", ".vault-staging/**"],
        },
        "managed_folders": [
            {"path": item.as_posix(), "class": _class_for(item.as_posix()), "title": _title(item.as_posix()), "purpose": _purpose_for(item.as_posix())}
            for item in paths
        ],
    }


def _write_control_records(root: Path) -> None:
    control = root / "00_PROJECT_CONTROL"
    records = {
        "project_identity.json": {
            "schema_version": 1, "project_name": "Adaptive Interface Synthesis", "status": "SCAFFOLD_ONLY_NOT_IMPLEMENTED", "source_of_initial_structure": "ORIGINAL_PROPOSED_FILE_TREE.txt",
        },
        "project_state.json": {
            "schema_version": 1, "state": "STRUCTURE_SCAFFOLDED", "implementation_status": "NOT_STARTED", "capability_status": "NONE_VERIFIED", "release_decision": "BLOCKED", "current_truth": "Only the file-tree scaffold and Russian Doll recovery system exist.", "next_action": "Confirm or correct PROJECT_VISION.md, then define one bounded first vertical slice.",
        },
        "current_pass.json": {
            "schema_version": 1, "pass_id": "SCAFFOLD_INITIALIZATION", "status": "COMPLETE", "claim": "Structural initialization only; no product behavior was tested.", "next_pass": "OWNER_VISION_CONFIRMATION_AND_FIRST_VERTICAL_SLICE_DEFINITION",
        },
        "supported_scope.json": {"schema_version": 1, "status": "NONE", "truth": "No program shape, platform, GUI behavior, or safety property is supported yet."},
        "unsupported_scope.json": {"schema_version": 1, "status": "ALL_PRODUCT_BEHAVIOR_UNIMPLEMENTED", "truth": "Every proposed runtime capability remains unsupported until separately evidenced."},
        "active_experiments.json": {"schema_version": 1, "experiments": [], "truth": "No experiments have begun."},
        "active_risks.json": {"schema_version": 1, "risks": ["Product vision is inferred from the file tree and awaits owner confirmation.", "No actual quarantine, sandbox, or fail-closed implementation exists yet."]},
        "unresolved_questions.json": {"schema_version": 1, "questions": ["What exact first program/application shape should the product support?", "What is the owner-approved product thesis and customer boundary?", "What safety authority is required before any program is executed?"]},
        "truth_register/verified_claims.json": {"schema_version": 1, "claims": [{"claim_id": "scaffold_exists", "status": "VERIFIED", "evidence": ["ORIGINAL_PROPOSED_FILE_TREE.txt", "russian_doll_config.json"]}]},
        "truth_register/unverified_claims.json": {"schema_version": 1, "claims": [{"claim_id": "proposed_product_vision", "status": "UNVERIFIED_INFERENCE", "reason": "Inferred from the supplied file tree; owner confirmation required."}]},
        "truth_register/disproven_claims.json": {"schema_version": 1, "claims": []},
        "truth_register/restricted_claims.json": {"schema_version": 1, "claims": [{"claim_id": "all_runtime_capabilities", "status": "RESTRICTED", "reason": "Not implemented; must not be marketed or relied upon."}]},
        "truth_register/claim_evidence_map.json": {"schema_version": 1, "map": {"scaffold_exists": ["ORIGINAL_PROPOSED_FILE_TREE.txt", "russian_doll_config.json", "PROPAGATION_MANIFEST.md"]}},
    }
    for relative, value in records.items():
        _write_json(control / relative, value, overwrite_scaffold=True)


def bootstrap(tree_path: Path, root: Path) -> None:
    root_name, nodes = parse_visual_tree(tree_path)
    root.mkdir(parents=True, exist_ok=True)
    directories = {Path("."), Path("tools")}
    (root / "tools").mkdir(parents=True, exist_ok=True)
    for relative, is_directory in nodes:
        if is_directory:
            directories.add(relative)
            (root / relative).mkdir(parents=True, exist_ok=True)
        else:
            directories.add(relative.parent)
            (root / relative.parent).mkdir(parents=True, exist_ok=True)
            _placeholder(root / relative, relative)
    target_tree = root / "ORIGINAL_PROPOSED_FILE_TREE.txt"
    if not target_tree.exists():
        shutil.copyfile(tree_path, target_tree)
    # This is the bootstrapper's owned configuration.  Re-running the
    # bootstrapper during setup repairs an earlier incomplete scaffold rather
    # than retaining an invalid generated configuration.
    _write_json(
        root / "russian_doll_config.json",
        _config(root_name.replace("_", " "), list(directories)),
        overwrite_scaffold=True,
    )
    for relative, contents in _root_documents(root, target_tree.name).items():
        (root / relative).write_text(contents, encoding="utf-8")
    _write_control_records(root)
    _write_json(root / "SCAFFOLD_MANIFEST.json", {
        "schema_version": 1,
        "status": "STRUCTURE_SCAFFOLDED_IMPLEMENTATION_NOT_STARTED",
        "source_tree": target_tree.name,
        "planned_directory_count": len(directories) - 1,
        "planned_file_count": sum(not item[1] for item in nodes),
        "truth": "The manifest records creation of proposed paths, not implementation or verification of their intended behavior.",
    }, overwrite_scaffold=True)
    print(f"BOOTSTRAP COMPLETE: root={root}")
    print(f"Declared directories: {len(directories) - 1}")
    print(f"Declared files: {sum(not item[1] for item in nodes)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a truthful Adaptive Interface Synthesis scaffold from a visual tree.")
    parser.add_argument("--tree", required=True, type=Path, help="source visual file tree")
    parser.add_argument("--root", required=True, type=Path, help="target project root")
    args = parser.parse_args()
    tree_path, root = args.tree.resolve(), args.root.resolve()
    if not tree_path.is_file():
        parser.error(f"tree file does not exist: {tree_path}")
    bootstrap(tree_path, root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
