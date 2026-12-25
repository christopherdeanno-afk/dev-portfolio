#!/usr/bin/env python3
"""One-time Conversation Foundry V4 workspace bootstrap."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
FENCE = chr(96) * 3
ROW = re.compile(r"(?P<prefix>(?:│   |    )*)(?:├── |└── )(?P<name>.+)$")

ROOT_FILES = {
    "README.md": """# Conversation Foundry — Development Workspace

Status: **PLANNED SCAFFOLD — NOT A CUSTOMER PACKAGE**

Conversation Foundry is intended to be a local-first conversation-library
application. A user should be able to import supplied conversation exports,
preserve originals, search and organize a local library, and deliberately
export, back up, restore, and move their information.

This is a private development and evidence workspace. Russian Doll navigation,
internal plans, experiments, evidence, and private materials must never ship.
Start with RUSSIAN_DOLL_READ_ME.md and START_HERE.md. No folder name is proof
that a product feature, policy, platform, or release is implemented or verified.
""",
    "PROJECT_TRUTH.md": """# Project Truth

Status: **INITIAL V4 WORKSPACE SCAFFOLD**

Verified now:
- the supplied Conversation Foundry topology has been created;
- every folder is managed by V4 Russian Doll navigation;
- navigation integrity must pass before handoff.

Not verified now:
- any product feature, importer, provider, format, policy, privacy property,
  offline operation, absence of AI runtime, package, platform, or release claim.

Vision and policy documents record intended direction, not proof. Add a claim only
when its bounded implementation and traceable evidence exist.
""",
    "PROJECT_VISION.md": """# Project Vision

Conversation Foundry is intended to be a user-owned local library for supported
conversation exports. It should preserve source material, build a deterministic
local library, enable search and organization, and support export, backup,
restore, and computer migration.

This is a vision, not a current capability statement.
""",
    "PRODUCT_DEFINITION.md": """# Product Definition

Working definition: an offline-first desktop application for importing and
organizing user-supplied conversation exports into a local, portable library.

Intended pillars are immutable source retention, deterministic processing,
user-controlled local data, and no required AI runtime or network-by-default
behavior. Every pillar remains planned until proven by requirements, tests, and
evidence.
""",
    "CURRENT_STATUS.md": """# Current Status

Current phase: **workspace and navigation bootstrap**

The supplied architecture tree has been instantiated as a V4 Russian Doll
development workspace. No functional application implementation was added.

Next decision: select the smallest evidence-backed vertical slice before code is
written. A sensible order is requirements, source custody, one bounded importer,
canonical records, storage, and local retrieval.
""",
    "SYSTEM_BOUNDARIES.md": """# System Boundaries

Development infrastructure and the future product are separate.

- Russian Doll, private notes, internal evidence, experiments, real exports, and
  host-specific material are development-only.
- Customer delivery must be built as a clean, separate package.
- A declared trust, format, integrity, or safety boundary must fail closed when
  it cannot be verified.
- A directory name is never a support or release claim.
""",
    "INTERNAL_MATERIAL_DO_NOT_SHIP.md": """# Internal Material — Do Not Ship

This development workspace contains private Russian Doll navigation and may later
contain internal plans, evidence, experiments, fixtures, and research.

Customer packages must exclude this material. Packaging and release verification
must prove the exclusion; this marker alone is not approval.
""",
    "VERSION": "0.0.0-dev\n",
}
POLICIES = {
    "OFFLINE_FIRST_POLICY.md", "NO_AI_RUNTIME_POLICY.md",
    "LOCAL_ONLY_DEFAULT_POLICY.md", "USER_DATA_OWNERSHIP_POLICY.md",
    "SOURCE_EXPORT_IMMUTABILITY_POLICY.md", "PRIVACY_MODEL.md",
    "DATA_PORTABILITY_POLICY.md", "FAIL_CLOSED_POLICY.md",
    "CUSTOMER_PACKAGE_BOUNDARY.md",
}


def pretty(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("_", " ").replace("-", " ").strip()).title()


def parse_tree(source: str) -> tuple[set[str], set[str]]:
    pattern = re.escape(FENCE) + r"text\s*\n(?P<body>.*?)\n" + re.escape(FENCE)
    block = re.search(pattern, source, re.DOTALL)
    if block is None:
        raise ValueError("Expected a fenced text tree.")
    lines = block.group("body").splitlines()
    if not lines or lines[0].strip() != "Conversation_Foundry/":
        raise ValueError("Expected Conversation_Foundry/ as the tree root.")

    folders: set[str] = set()
    files: set[str] = set()
    parents = {0: ""}
    for line in lines[1:]:
        if not line.strip() or not line.strip("│ "):
            continue
        match = ROW.match(line)
        if match is None:
            raise ValueError(f"Unparseable tree row: {line!r}")
        level = len(match.group("prefix")) // 4
        parent = parents.get(level)
        if parent is None:
            raise ValueError(f"Tree row has no parent: {line!r}")
        name = match.group("name")
        relative = f"{parent}/{name.rstrip('/')}".strip("/")
        if name.endswith("/"):
            folders.add(relative)
            parents[level + 1] = relative
        else:
            files.add(relative)
    if not folders or not files:
        raise ValueError("The supplied tree must produce folders and files.")
    return folders, files


def has_child(path: str, folders: set[str]) -> bool:
    return any(candidate.startswith(path + "/") for candidate in folders)


def managed_entry(path: str, folders: set[str]) -> dict[str, str]:
    if path == ".":
        return {
            "path": ".",
            "class": "A",
            "title": "Conversation Foundry Development Root",
            "purpose": (
                "Development command center for Conversation Foundry. V4 navigation integrity "
                "maintains no-context recovery, managed-folder coverage, and verified propagation "
                "for this private development workspace; it is not customer runtime material."
            ),
        }

    parts = Path(path).parts
    title = pretty(parts[-1])
    parent = pretty(parts[-2]) if len(parts) > 1 else "Conversation Foundry"
    if parts[0] == "48_INTERNAL_PRIVATE_DEVELOPMENT":
        purpose = (
            f"Private non-shipping {title} workspace within {parent}. It must remain outside "
            "customer packages until clean-package exclusion checks are complete."
        )
    elif len(parts) == 1:
        purpose = (
            f"Top-level Conversation Foundry area for {title}. The supplied topology declares "
            "intended scope; no implementation or support claim exists yet."
        )
    elif has_child(path, folders):
        purpose = (
            f"Planned coordination workspace for {title} within {parent}. Define scope, "
            "contracts, evidence, and ownership before treating it as implemented."
        )
    else:
        purpose = (
            f"Planned leaf workspace for {title} within {parent}. Add only bounded, "
            "evidence-backed work when this scope becomes active."
        )
    return {
        "path": path,
        "class": "B" if len(parts) == 1 or has_child(path, folders) else "C",
        "title": title,
        "purpose": purpose,
    }


def scaffold_file(relative: str) -> str:
    name = Path(relative).name
    title = pretty(Path(relative).stem)
    if relative in ROOT_FILES:
        return ROOT_FILES[relative]
    if name in POLICIES:
        return (
            f"# {title}\\n\\n"
            "Status: **PROPOSED POLICY — NOT YET VERIFIED**\\n\\n"
            "This is a planned boundary. It establishes no product guarantee until "
            "requirements, implementation, tests, and evidence are accepted.\\n"
        )
    if name.endswith(".schema.json"):
        return json.dumps(
            {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "title": title,
                "description": "Planned scaffold; no schema contract exists yet.",
                "type": "object",
                "additionalProperties": True,
            },
            indent=2,
        ) + "\\n"
    if name.endswith(".json"):
        return json.dumps(
            {
                "status": "planned_scaffold",
                "title": title,
                "source": "Conversation Foundry supplied workspace blueprint",
                "note": "No operational contract or verified claim exists yet.",
            },
            indent=2,
        ) + "\\n"
    if name.endswith(".jsonl"):
        return json.dumps({"status": "planned_scaffold", "note": "No records retained yet."}) + "\\n"
    if name.endswith(".sha256"):
        return "# PLANNED SCAFFOLD — no checksum has been generated.\\n"
    if name in {"VERSION", "CANONICAL_FORMAT_VERSION"}:
        return "0.0.0-dev\\n"
    if name.endswith(".txt"):
        return f"PLANNED SCAFFOLD — {title}. No operational content has been added.\\n"
    if name.endswith(".md"):
        return (
            f"# {title}\\n\\n"
            "Status: **PLANNED SCAFFOLD — NOT YET IMPLEMENTED OR VERIFIED**\\n\\n"
            "This file was created from the supplied Conversation Foundry workspace "
            "blueprint. Add bounded requirements, implementation detail, and evidence "
            "before making a capability or support claim.\\n"
        )
    return f"PLANNED SCAFFOLD — {title}\\n"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix != ".py":
        content = content.replace("\\\\n", "\n")
    path.write_text(content, encoding="utf-8")


def install_v4(v4_root: Path) -> None:
    engine = v4_root / "tools" / "russian_doll.py"
    guide = v4_root / "RUSSIAN_DOLL_READ_ME.md"
    if not engine.is_file() or not guide.is_file():
        raise FileNotFoundError("V4 source lacks its engine or read-me.")
    shutil.copy2(engine, TOOLS / "russian_doll.py")
    read_me = guide.read_text(encoding="utf-8").replace(
        "This V4 testcase is both the reference implementation and a working example of the system.",
        "Conversation Foundry uses this V4 system as private development infrastructure.",
    )
    read_me += (
        "\\n## Conversation Foundry boundary\\n\\n"
        "Russian Doll is used here only for private development context recovery, navigation, "
        "and auditability. It must be excluded from every customer package.\\n"
    )
    write(ROOT / "RUSSIAN_DOLL_READ_ME.md", read_me)
    write(
        TOOLS / "test_navigation_integrity.py",
        '''#!/usr/bin/env python3
"""Generic V4 relocation and tamper regression checks."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(root: Path, *args: str, expected: int = 0) -> str:
    result = subprocess.run(
        [sys.executable, str(root / "tools" / "russian_doll.py"), *args],
        cwd=root, text=True, capture_output=True, check=False,
    )
    if result.returncode != expected:
        raise AssertionError(f"Expected {expected}, got {result.returncode}: {args}\\n{result.stdout}\\n{result.stderr}")
    return result.stdout


def expect_failure(root: Path, path: Path) -> None:
    path.write_text(path.read_text(encoding="utf-8") + "\\ntamper\\n", encoding="utf-8")
    if "Generated navigation mismatches: 0" in run(root, "verify", expected=1):
        raise AssertionError(f"Expected generated mismatch for {path}")
    run(root, "refresh")
    run(root, "verify")


def main() -> int:
    config = json.loads((ROOT / "russian_doll_config.json").read_text(encoding="utf-8"))
    label = config["tree"]["root_label"]
    with tempfile.TemporaryDirectory(prefix="conversation-foundry-v4-") as temporary:
        copy = Path(temporary) / "incidental_extraction_name"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__"))
        run(copy, "refresh")
        run(copy, "verify")
        start = copy / "START_HERE.md"
        if f"{label}/" not in start.read_text(encoding="utf-8"):
            raise AssertionError("Configured root label was not preserved on relocation.")
        start.write_text(start.read_text(encoding="utf-8").replace(label + "/", "incidental_extraction_name/", 1), encoding="utf-8")
        if "START_HERE.md differs from canonical generated content" not in run(copy, "verify", expected=1):
            raise AssertionError("Root tree tamper was not detected.")
        run(copy, "refresh")
        run(copy, "verify")
        expect_failure(copy, copy / "FILE_TREE.md")
        expect_failure(copy, copy / "FILE_TREE.txt")
        expect_failure(copy, copy / "PROPAGATION_MANIFEST.md")
        config_path = copy / "russian_doll_config.json"
        altered = json.loads(config_path.read_text(encoding="utf-8"))
        altered["managed_folders"][0]["purpose"] = "No matching navigation terms."
        config_path.write_text(json.dumps(altered, indent=2) + "\\n", encoding="utf-8")
        if "Navigation contract issues: 0" in run(copy, "verify", expected=1):
            raise AssertionError("Root purpose drift was not detected.")
    print("V4 navigation integrity regression checks: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
''',
    )


def add_adaptation_docs(source: str) -> None:
    write(ROOT / "00_PROJECT_CONTROL" / "WORKSPACE_BLUEPRINT_SOURCE.txt", source)
    write(
        ROOT / "00_PROJECT_CONTROL" / "V4_TOPOLOGY_ADAPTATION.md",
        """# V4 Topology Adaptation

The original supplied tree is retained in WORKSPACE_BLUEPRINT_SOURCE.txt. Every
declared directory and file has been created as a planned scaffold.

Private additions are russian_doll_config.json, the V4 engine in tools, its
relocation/tamper regression check, RUSSIAN_DOLL_READ_ME.md, and generated
navigation documents. They are development infrastructure, not product runtime.

Scoped trees are limited to depth three. The root remains a usable numbered-area
map; each chosen area reveals its next level locally. FILE_TREE artifacts retain
the full inventory without forcing a cold reader to load the whole workspace.
""",
    )
    write(
        ROOT / "00_PROJECT_CONTROL" / "WORKSPACE_BOOTSTRAP_EVIDENCE.md",
        """# Workspace Bootstrap Evidence

Status: **STRUCTURAL BOOTSTRAP ONLY**

This record covers creation of the supplied topology and private V4 Russian Doll
navigation infrastructure. It does not verify a product feature, provider,
format, privacy promise, offline behavior, no-AI-runtime condition, customer
package, or release.
""",
    )
    write(
        ROOT / "48_INTERNAL_PRIVATE_DEVELOPMENT" / "russian_doll_system" / "V4_ADOPTION.md",
        """# Russian Doll V4 Adoption — Internal Only

Conversation Foundry uses Russian Doll V4 for cold-start navigation,
managed-folder coverage, propagation integrity, and context recovery. Do not
copy this tooling, configuration, generated navigation, or private records into
a customer package.
""",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tree", type=Path, required=True)
    parser.add_argument("--v4-source-root", type=Path, required=True)
    args = parser.parse_args()

    if [path for path in ROOT.iterdir() if path != TOOLS]:
        raise RuntimeError("Refusing to bootstrap a populated workspace.")
    if [
        path
        for path in TOOLS.iterdir()
        if path not in {Path(__file__), TOOLS / "__pycache__"}
    ]:
        raise RuntimeError("Refusing to bootstrap a populated tools directory.")

    source = args.tree.read_text(encoding="utf-8")
    folders, files = parse_tree(source)
    folders.add("tools")
    for folder in sorted(folders, key=lambda item: (len(Path(item).parts), item.lower())):
        (ROOT / folder).mkdir(parents=True, exist_ok=True)
    for relative in sorted(files):
        write(ROOT / relative, scaffold_file(relative))

    install_v4(args.v4_source_root)
    add_adaptation_docs(source)
    ordered = sorted(folders, key=lambda item: (len(Path(item).parts), item.lower()))
    config = {
        "project_name": "Conversation Foundry — V4 Development Workspace",
        "policy": {
            "finish_me_status": "INCOMPLETE",
            "finish_me_alert": "PLANNED SCAFFOLD: NO PRODUCT FEATURE, POLICY, OR RELEASE CLAIM IS VERIFIED.",
            "update_rule": "Any substantive change is incomplete until local truth, ancestor context, evidence, and generated navigation are synchronized.",
        },
        "tree": {
            "max_depth": 10,
            "ignore_names": [".git", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".venv", "__pycache__"],
            "root_label": "CONVERSATION_FOUNDRY_DEVELOPMENT_WORKSPACE",
        },
        "propagation": {
            "digest_exclude_globs": ["FILE_TREE.md", "FILE_TREE.txt", "PROPAGATION_MANIFEST.md", "START_HERE.md", "41_REPORTS/*"],
        },
        "navigation": {
            "required_root_purpose_terms": ["Conversation Foundry", "V4 navigation integrity"],
        },
        "managed_folders": [managed_entry(".", folders), *(managed_entry(path, folders) for path in ordered)],
    }
    write(ROOT / "russian_doll_config.json", json.dumps(config, indent=2) + "\\n")
    print(f"Created {len(folders)} managed folders and {len(files)} declared blueprint files.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        print(f"bootstrap error: {error}", file=sys.stderr)
        raise SystemExit(2)
