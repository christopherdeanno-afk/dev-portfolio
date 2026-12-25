#!/usr/bin/env python3
"""Portable Russian Doll recovery manager for Adaptive Interface Synthesis.

The manager owns generated recovery documents, folder inclusion, and content
digests.  It does not turn scaffold structure into product truth: current
truth is read from the authored root/control records and must be evidenced.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys
from typing import Any, Iterable


CONFIG_NAME = "russian_doll_config.json"
MANIFEST_NAME = "PROPAGATION_MANIFEST.md"
AUTO_PURPOSE = "NEEDS_AUTHORED_PURPOSE_BEFORE_IMPLEMENTATION_OR_RELEASE"
TREE_BEGIN = "<!-- BEGIN_SCOPED_TREE -->"
TREE_END = "<!-- END_SCOPED_TREE -->"
CLASS_DOCS = {
    "A": ("START_HERE.md", "BREADCRUMB.md", "TODO_FINISH_ME.md", "README.md", "WORKFLOW.md", "CHECKLIST.md", "EVIDENCE_LOG.md", "CHANGELOG.md", "HANDOFF.md", "REQUIREMENTS.md", "IMPLEMENTATION_PLAN.md", "QA_TEST_PLAN.md", "RELEASE_GATE.md", "INCIDENT_AND_ESCALATION.md", "DESIGN_TO_DOC_ALIGNMENT.md", "MASTER_INDEX.md", "STATUS_DASHBOARD.md", "FILE_TREE.md", "FILE_TREE.txt"),
    "B": ("START_HERE.md", "BREADCRUMB.md", "TODO_FINISH_ME.md", "README.md", "WORKFLOW.md", "CHECKLIST.md", "EVIDENCE_LOG.md", "HANDOFF.md", "REQUIREMENTS.md", "RELEASE_GATE.md", "DESIGN_TO_DOC_ALIGNMENT.md", "FILE_TREE.md", "FILE_TREE.txt"),
    "C": ("START_HERE.md", "BREADCRUMB.md", "TODO_FINISH_ME.md", "README.md", "HANDOFF.md", "REQUIREMENTS.md", "FILE_TREE.md", "FILE_TREE.txt"),
    "D": ("START_HERE.md", "README.md", "TODO_FINISH_ME.md", "HANDOFF.md", "FILE_TREE.md", "FILE_TREE.txt"),
}


class RussianDollError(RuntimeError):
    pass


def root_from(argument: str | None) -> Path:
    return Path(argument).resolve() if argument else Path(__file__).resolve().parents[1]


def load_config(root: Path) -> dict[str, Any]:
    try:
        value = json.loads((root / CONFIG_NAME).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise RussianDollError(f"cannot load Russian Doll config: {exc}") from exc
    for key in ("project_name", "system_version", "policy", "tree", "propagation", "managed_folders"):
        if key not in value:
            raise RussianDollError(f"config lacks {key}")
    return value


def write_config(root: Path, config: dict[str, Any]) -> None:
    (root / CONFIG_NAME).write_text(json.dumps(config, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def entries(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for entry in config["managed_folders"]:
        if not isinstance(entry, dict) or not all(isinstance(entry.get(key), str) and entry[key].strip() for key in ("path", "class", "title", "purpose")):
            raise RussianDollError("every managed folder needs path/class/title/purpose")
        path = entry["path"]
        # `.` is the intentional, required project-root entry.  Path('.')
        # includes a dot part, so validate it before applying the normal
        # relative-folder rules.
        root_entry = path == "."
        if (not root_entry and (Path(path).is_absolute() or ".." in Path(path).parts)) or entry["class"] not in CLASS_DOCS or path in result:
            raise RussianDollError(f"invalid managed path: {path}")
        result[path] = entry
    return result


def ignored(config: dict[str, Any]) -> set[str]:
    names = config["tree"].get("ignore_names", [])
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        raise RussianDollError("tree.ignore_names must be a string list")
    return set(names)


def relative(path: Path, root: Path) -> str:
    value = path.relative_to(root).as_posix()
    return "." if value == "." else value


def discover(root: Path, ignored_names: set[str]) -> list[str]:
    found = ["."]
    for folder, child_names, _files in os.walk(root, topdown=True, followlinks=False):
        child_names[:] = sorted((name for name in child_names if name not in ignored_names), key=str.lower)
        current = Path(folder)
        found.extend(relative(current / name, root) for name in child_names)
    return sorted(set(found), key=lambda item: (item != ".", item))


def folder_class(path: str) -> str:
    if path == ".":
        return "A"
    depth = len(Path(path).parts)
    return "B" if depth == 1 else "C" if depth <= 3 else "D"


def folder_title(path: str) -> str:
    return "Project Root" if path == "." else " ".join(part.replace("_", " ").title() for part in Path(path).parts)


def sync(root: Path, config: dict[str, Any]) -> tuple[list[str], list[str]]:
    known = entries(config)
    for entry in known.values():
        (root / entry["path"]).mkdir(parents=True, exist_ok=True)
    found = discover(root, ignored(config))
    added, removed = [], []
    for path in found:
        if path not in known:
            known[path] = {"path": path, "class": folder_class(path), "title": folder_title(path), "purpose": AUTO_PURPOSE}
            added.append(path)
    for path in list(known):
        if path not in found:
            del known[path]
            removed.append(path)
    config["managed_folders"] = [known[path] for path in sorted(known, key=lambda item: (item != ".", item))]
    write_config(root, config)
    return added, removed


def excluded(name: str, patterns: Iterable[str]) -> bool:
    return any(name.startswith(pattern[:-2]) if pattern.endswith("/**") else Path(name).match(pattern) for pattern in patterns)


def files_under(folder: Path, root: Path, ignored_names: set[str]) -> list[Path]:
    result: list[Path] = []
    for current, child_names, files in os.walk(folder, topdown=True, followlinks=False):
        child_names[:] = [name for name in child_names if name not in ignored_names]
        result.extend(Path(current) / name for name in files)
    return result


def digest(paths: Iterable[Path], root: Path, patterns: list[str]) -> str:
    value = hashlib.sha256()
    for path in sorted(paths, key=lambda item: item.relative_to(root).as_posix()):
        name = path.relative_to(root).as_posix()
        if excluded(name, patterns):
            continue
        value.update(name.encode("utf-8")); value.update(b"\0")
        value.update(path.read_bytes()); value.update(b"\0")
    return value.hexdigest()


def digests(root: Path, config: dict[str, Any]) -> tuple[str, dict[str, str]]:
    """Compute every subtree digest in one filesystem/read pass.

    The original implementation re-walked and re-read the same files once for
    every managed folder. With more than a thousand Russian Doll scopes that
    became quadratic. Files are already globally sorted by root-relative path,
    so feeding each file to the hashers for its managed ancestors preserves the
    exact per-subtree ordering contract while reading each file only once.
    """
    names = ignored(config)
    patterns = config["propagation"].get("digest_exclude_globs", [])
    if not isinstance(patterns, list) or not all(isinstance(item, str) for item in patterns):
        raise RussianDollError("digest exclusions must be a string list")
    known = entries(config)
    hashers = {path: hashlib.sha256() for path in known}
    all_files = sorted(files_under(root, root, names), key=lambda item: item.relative_to(root).as_posix())
    for file_path in all_files:
        name = file_path.relative_to(root).as_posix()
        if excluded(name, patterns):
            continue
        data = file_path.read_bytes()
        ancestors = ["."]
        current = Path()
        for part in Path(name).parent.parts:
            current /= part
            ancestors.append(current.as_posix())
        for ancestor in ancestors:
            hasher = hashers.get(ancestor)
            if hasher is not None:
                hasher.update(name.encode("utf-8"))
                hasher.update(b"\0")
                hasher.update(data)
                hasher.update(b"\0")
    values = {path: hasher.hexdigest() for path, hasher in hashers.items()}
    return values["."], values


def tree(folder: Path, depth_limit: int, ignored_names: set[str], root_label: str | None = None) -> str:
    """Render a stable scoped tree.

    The project root is frequently staged beneath a temporary directory before
    it is packaged. Its rendered label must identify the declared project,
    not that incidental staging directory; nested folders retain their local
    names.
    """
    lines = [f"{root_label or folder.name}/"]
    def visit(current: Path, prefix: str, depth: int) -> None:
        if depth > depth_limit:
            return
        children = sorted((item for item in current.iterdir() if item.name not in ignored_names), key=lambda item: (item.is_file(), item.name.lower()))
        for index, item in enumerate(children):
            last = index == len(children) - 1
            lines.append(f"{prefix}{'└──' if last else '├──'} {item.name}{'/' if item.is_dir() else ''}")
            if item.is_dir() and not item.is_symlink():
                visit(item, prefix + ("    " if last else "│   "), depth + 1)
    visit(folder, "", 1)
    return "\n".join(lines)


def root_tree_label(entry: dict[str, Any]) -> str:
    return entry["title"].replace(" ", "_")


def ancestors(path: str) -> list[str]:
    result = ["."]
    if path != ".":
        current = Path()
        for part in Path(path).parts:
            current /= part
            result.append(current.as_posix())
    return result


def generated_timestamp(text: str) -> str | None:
    for prefix in ("- Generated at UTC: `", "Generated at UTC: `"):
        for line in text.splitlines():
            if line.startswith(prefix) and line.endswith("`"):
                return line[len(prefix):-1]
    return None


def render_manifest(created: str, overall: str, per_folder: dict[str, str]) -> str:
    manifest = ["# Propagation Manifest", "", f"Generated at UTC: `{created}`", f"Project digest: `{overall}`", "", "## Truth Contract", "", "- Every non-excluded folder is managed.", "- Structure is not a capability claim.", "- A meaningful change is incomplete until refresh, verify, semantic navigation, and project gate pass.", "- Auto-discovered folders require an authored purpose before implementation or release.", "", "## Folder Digests", ""]
    manifest.extend(f"- `{path}` → `{per_folder[path]}`" for path in per_folder)
    return "\n".join(manifest) + "\n"


def render_start(entry: dict[str, Any], config: dict[str, Any], overall: str, per_folder: dict[str, str], created: str, local_tree: str) -> str:
    path = entry["path"]
    required = "\n".join(f"- `{name}`" for name in CLASS_DOCS[entry["class"]])
    ancestor_lines = "\n".join(f"- `{item}`" for item in ancestors(path))
    return f"""# START HERE — {entry['title']}

FINISH_ME_STATUS: {config['policy']['finish_me_status']}
FINISH_ME_ALERT: {config['policy']['finish_me_alert']}

Folder class: `{entry['class']}`
Folder path: `{path}`

Purpose: {entry['purpose']}

## Truth Before Action

This folder may be structurally present without any implementation. Read its README and HANDOFF before assuming a capability. Read root `PROJECT_TRUTH.md` before making project-level claims.

## Recovery Contract

- Project digest: `{overall}`
- Folder subtree digest: `{per_folder[path]}`
- Generated at UTC: `{created}`
- A meaningful change is incomplete until `python3 tools/russian_doll.py refresh`, `verify`, semantic-navigation check, and project gate pass.

## Command Quickstart

1. `python3 tools/russian_doll.py doctor`
2. `python3 tools/russian_doll.py verify`
3. `python3 tools/russian_doll.py refresh`
4. `python3 tools/fill_navigation_docs.py --check`
5. `python3 tools/project_gate.py`

## Required Documents

{required}

## Ancestor Chain

{ancestor_lines}

{TREE_BEGIN}
```text
{local_tree}
```
{TREE_END}
"""


def render_file_tree(created: str, local_tree: str) -> str:
    return f"# File Tree\n\nGenerated at UTC: `{created}`\n\n```text\n{local_tree}\n```\n"


def file_inventory(folder: Path, ignored_names: set[str]) -> str:
    inventory = [
        relative(item, folder) + ("/" if item.is_dir() else "")
        for item in sorted(folder.rglob("*"))
        if not any(part in ignored_names for part in item.parts)
    ]
    return "\n".join(inventory) + "\n"


def authored_template(name: str, entry: dict[str, Any], policy: dict[str, Any]) -> str:
    status, alert = policy["finish_me_status"], policy["finish_me_alert"]
    header = f"FINISH_ME_STATUS: {status}\nFINISH_ME_ALERT: {alert}\n\n"
    purpose = entry["purpose"]
    simple = {
        "README.md": f"# {entry['title']}\n\n{header}Purpose: {purpose}\n\nCurrent truth: this scope is scaffold-only unless local evidence explicitly says otherwise.\n",
        "TODO_FINISH_ME.md": f"# TODO — {entry['title']}\n\n{header}- [ ] Define the smallest evidence-backed behavior in this scope.\n- [ ] Record what remains unimplemented.\n- [ ] Refresh, verify, and gate from project root.\n",
        "BREADCRUMB.md": f"# Breadcrumb — {entry['title']}\n\n1. Read `START_HERE.md`.\n2. Read local README and HANDOFF.\n3. Follow the ancestor chain to root when context is missing.\n",
        "WORKFLOW.md": "# Workflow\n\n1. Inspect.\n2. State the boundary and evidence plan.\n3. Change narrowly.\n4. Test or retain failure.\n5. Update truth.\n6. Refresh, verify, and gate.\n",
        "CHECKLIST.md": "# Checklist\n\n- [ ] Scope and truth are understood.\n- [ ] New claims have evidence.\n- [ ] Unfinished work is explicit.\n- [ ] Russian Doll and project gate pass.\n",
        "EVIDENCE_LOG.md": "# Evidence Log\n\nDate:\nAction:\nInputs:\nCommands:\nArtifacts:\nResult:\nUnfinished / limits:\n",
        "CHANGELOG.md": "# Changelog\n\n## Scaffold initialization\n\n- Russian Doll recovery documents installed.\n- No product behavior implemented.\n",
        "HANDOFF.md": "# Handoff\n\nCurrent status: SCAFFOLD_ONLY / NOT_IMPLEMENTED\n\nKnown blockers: No local capability is verified.\n\nNext action: Read root PROJECT_TRUTH.md, then define one bounded evidence-backed task.\n",
        "REQUIREMENTS.md": f"# Requirements\n\n- This scope may contain only work consistent with: {purpose}\n- Unknown/unsafe/unsupported behavior must be retained and reported, not guessed.\n- No capability claim exists without traceable evidence.\n",
        "IMPLEMENTATION_PLAN.md": "# Implementation Plan\n\n1. Define a narrow contract.\n2. Implement the smallest testable behavior.\n3. Preserve evidence and failures.\n4. Update truth before claiming progress.\n",
        "QA_TEST_PLAN.md": "# QA Test Plan\n\n1. Define expected and rejected behavior.\n2. Run controlled tests.\n3. Retain commands and artifacts.\n4. Check claims against evidence.\n",
        "RELEASE_GATE.md": "# Release Gate\n\nDecision: BLOCKED\n\nReason: scaffold structure and planned documentation are not product evidence.\n",
        "INCIDENT_AND_ESCALATION.md": "# Incident and Escalation\n\nEscalate if evidence is lost, an original is mutated, an unsafe action occurs, or documentation claims more than the evidence supports. Preserve artifacts before repair.\n",
        "DESIGN_TO_DOC_ALIGNMENT.md": f"# Design-to-Documentation Alignment\n\nDesign boundary: {purpose}\n\nDocumentation rule: planned structure is not implemented behavior. README/HANDOFF/START_HERE must state current evidence, limits, and next action.\n",
        "MASTER_INDEX.md": "# Master Index\n\n- `START_HERE.md` — recovery digest and tree\n- `README.md` — local purpose and truth\n- `HANDOFF.md` — status/blockers/next action\n- `FILE_TREE.md` — generated inventory\n",
        "STATUS_DASHBOARD.md": "# Status Dashboard\n\nOverall: SCAFFOLD_ONLY / IMPLEMENTATION_NOT_STARTED / NO_CAPABILITY_VERIFIED\n",
    }
    return simple.get(name, "")


def ensure_authored(root: Path, config: dict[str, Any]) -> None:
    for entry in entries(config).values():
        folder = root / entry["path"]
        folder.mkdir(parents=True, exist_ok=True)
        for name in CLASS_DOCS[entry["class"]]:
            if name in {"START_HERE.md", "FILE_TREE.md", "FILE_TREE.txt"}:
                continue
            path = folder / name
            if not path.exists():
                path.write_text(authored_template(name, entry, config["policy"]), encoding="utf-8")


def write_generated(root: Path, config: dict[str, Any]) -> None:
    overall, per_folder = digests(root, config)
    created = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    all_entries = entries(config)
    (root / MANIFEST_NAME).write_text(render_manifest(created, overall, per_folder), encoding="utf-8")
    max_depth = config["tree"].get("max_depth", 4)
    for path, entry in all_entries.items():
        folder = root / path
        local_tree = tree(folder, max_depth, ignored(config), root_tree_label(entry) if path == "." else None)
        (folder / "START_HERE.md").write_text(render_start(entry, config, overall, per_folder, created, local_tree), encoding="utf-8")
        (folder / "FILE_TREE.md").write_text(render_file_tree(created, local_tree), encoding="utf-8")
        (folder / "FILE_TREE.txt").write_text(file_inventory(folder, ignored(config)), encoding="utf-8")


def report(root: Path, config: dict[str, Any]) -> tuple[list[str], list[str], list[str], list[str]]:
    known, found = entries(config), discover(root, ignored(config))
    unmanaged = sorted(set(found) - set(known), key=lambda item: (item != ".", item))
    missing, stale, auto = [], [], []
    overall, per_folder = digests(root, config)
    max_depth = config["tree"].get("max_depth", 4)
    for path, entry in known.items():
        if entry["purpose"] == AUTO_PURPOSE:
            auto.append(path)
        folder = root / path
        for name in CLASS_DOCS[entry["class"]]:
            if not (folder / name).is_file():
                missing.append(f"{path}/{name}")
        start = folder / "START_HERE.md"
        start_text = start.read_text(encoding="utf-8") if start.is_file() else ""
        created = generated_timestamp(start_text)
        local_tree = tree(folder, max_depth, ignored(config), root_tree_label(entry) if path == "." else None)
        if not created or start_text != render_start(entry, config, overall, per_folder, created, local_tree):
            stale.append(f"{path}/START_HERE.md")
            continue
        file_tree = folder / "FILE_TREE.md"
        if not file_tree.is_file() or file_tree.read_text(encoding="utf-8") != render_file_tree(created, local_tree):
            stale.append(f"{path}/FILE_TREE.md")
        file_tree_text = folder / "FILE_TREE.txt"
        if not file_tree_text.is_file() or file_tree_text.read_text(encoding="utf-8") != file_inventory(folder, ignored(config)):
            stale.append(f"{path}/FILE_TREE.txt")
    manifest = root / MANIFEST_NAME
    manifest_text = manifest.read_text(encoding="utf-8") if manifest.is_file() else ""
    manifest_created = generated_timestamp(manifest_text)
    if not manifest_created or manifest_text != render_manifest(manifest_created, overall, per_folder):
        stale.append(MANIFEST_NAME)
    return unmanaged, missing, stale, auto


def verify(root: Path, config: dict[str, Any]) -> int:
    unmanaged, missing, stale, auto = report(root, config)
    print("RUSSIAN DOLL VERIFY REPORT")
    print(f"Managed folders: {len(config['managed_folders'])}")
    print(f"Unmanaged folders: {len(unmanaged)}")
    print(f"Missing required documents: {len(missing)}")
    print(f"Stale generated documentation: {len(stale)}")
    print(f"Auto-purpose folders awaiting refinement: {len(auto)}")
    for label, items in (("Unmanaged", unmanaged), ("Missing", missing), ("Stale", stale), ("Auto-purpose", auto)):
        if items:
            print(f"\n{label}:")
            print("\n".join(f"- {item}" for item in items))
    return 1 if unmanaged or missing or stale or auto else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage Russian Doll recovery documentation.")
    parser.add_argument("--root", help="project root; default is parent of tools/")
    parser.add_argument("command", choices=("sync", "scaffold", "refresh", "verify", "doctor", "fullpass"))
    args = parser.parse_args()
    try:
        root, config = root_from(args.root), load_config(root_from(args.root))
        if args.command == "sync":
            added, removed = sync(root, config); print(f"SYNC added={len(added)} removed={len(removed)}"); return 0
        if args.command == "doctor":
            print(f"RUSSIAN DOLL DOCTOR\nRoot: {root}\nProject: {config['project_name']}\nSystem version: {config['system_version']}")
            return verify(root, config)
        if args.command in {"scaffold", "refresh", "fullpass"}:
            added, removed = sync(root, config)
            ensure_authored(root, config)
            write_generated(root, config)
            print(f"REFRESH complete; auto-added={len(added)} removed={len(removed)}")
            return verify(root, config) if args.command == "fullpass" else 0
        return verify(root, config)
    except RussianDollError as exc:
        print(f"RUSSIAN DOLL ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
