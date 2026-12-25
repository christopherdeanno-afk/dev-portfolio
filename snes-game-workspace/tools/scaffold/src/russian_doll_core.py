#!/usr/bin/env python3
"""
Russian Doll Documentation System Manager

Commands:
  sync      - auto-discover folders and persist managed folder config
  scaffold  - create missing docs and generate scoped trees
  refresh   - regenerate scoped trees and file tree snapshots
  verify    - validate required docs and tree markers
  audit     - alias of verify with non-zero on failures
  doctor    - print environment and config diagnostics
  fullpass  - scaffold + refresh + verify
  upgrade   - rewrite required docs with hardened templates + fullpass
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

CONFIG_NAME = "russian_doll_config.json"
TREE_BEGIN = "<!-- BEGIN_SCOPED_TREE -->"
TREE_END = "<!-- END_SCOPED_TREE -->"
SYSTEM_VERSION = "5.0.1-bootstrap-unbounded-tree"
DEFAULT_IGNORE_NAMES = [
    ".git",
    ".venv",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache"
]
DEFAULT_PROPAGATION_EXCLUDE_GLOBS = [
    "START_HERE.md",
    "FILE_TREE.md",
    "FILE_TREE.txt",
    "PROPAGATION_MANIFEST.md",
    "reports/*",
]
ROOT_MANIFEST_PATH = "PROPAGATION_MANIFEST.md"
DOCUMENTATION_STATES = {"planned", "partial", "active", "historical"}

FULL_FOLDER_DOCS: List[str] = [
    "START_HERE.md",
    "BREADCRUMB.md",
    "TODO_FINISH_ME.md",
    "README.md",
    "WORKFLOW.md",
    "CHECKLIST.md",
    "EVIDENCE_LOG.md",
    "CHANGELOG.md",
    "HANDOFF.md",
    "REQUIREMENTS.md",
    "IMPLEMENTATION_PLAN.md",
    "QA_TEST_PLAN.md",
    "RELEASE_GATE.md",
    "INCIDENT_AND_ESCALATION.md",
    "DESIGN_TO_DOC_ALIGNMENT.md",
    "MASTER_INDEX.md",
    "STATUS_DASHBOARD.md",
    "FILE_TREE.md",
    "FILE_TREE.txt",
]

# Folder classes may still describe architectural position/purpose, but they do
# NOT reduce Russian Doll coverage.  Every managed folder gets the entire local
# recovery/document contract without exception.
CLASS_DOCS: Dict[str, List[str]] = {
    "A": list(FULL_FOLDER_DOCS),
    "B": list(FULL_FOLDER_DOCS),
    "C": list(FULL_FOLDER_DOCS),
}



def load_config(root: Path) -> dict:
    cfg_path = root / CONFIG_NAME
    if not cfg_path.exists():
        raise SystemExit(f"Missing config: {cfg_path}")
    try:
        return json.loads(cfg_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(
            f"Invalid JSON in {cfg_path} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc


def resolve_managed_folder(root: Path, path_str: str) -> Path:
    folder = (root / path_str).resolve()
    try:
        folder.relative_to(root.resolve())
    except ValueError as exc:
        raise SystemExit(f"Managed folder escapes root: {path_str}") from exc
    return folder


def normalize_config(root: Path, cfg: dict) -> dict:
    if not isinstance(cfg, dict):
        raise SystemExit("Config must be a JSON object.")

    project_name = str(cfg.get("project_name", "Russian Doll System")).strip()
    policy = cfg.get("policy")
    managed = cfg.get("managed_folders")

    if not isinstance(policy, dict):
        raise SystemExit("Config key 'policy' must be an object.")
    if not isinstance(managed, list) or not managed:
        raise SystemExit("Config key 'managed_folders' must be a non-empty array.")

    if not str(policy.get("finish_me_status", "")).strip():
        raise SystemExit("policy.finish_me_status is required.")
    if not str(policy.get("finish_me_alert", "")).strip():
        raise SystemExit("policy.finish_me_alert is required.")

    tree_cfg = cfg.get("tree", {})
    if tree_cfg is None:
        tree_cfg = {}
    if not isinstance(tree_cfg, dict):
        raise SystemExit("Config key 'tree' must be an object when present.")

    ignore_names = tree_cfg.get("ignore_names", DEFAULT_IGNORE_NAMES)
    if not isinstance(ignore_names, list) or not all(isinstance(x, str) for x in ignore_names):
        raise SystemExit("tree.ignore_names must be an array of strings.")
    ignore_names = sorted(set(ignore_names))

    root_label = str(tree_cfg.get("root_label", "")).strip()
    if not root_label:
        raise SystemExit("tree.root_label is required and cannot be empty.")
    if any(char in root_label for char in ("/", "\\", "\n", "\r")):
        raise SystemExit("tree.root_label must be a single published label, not a path.")

    propagation_cfg = cfg.get("propagation", {})
    if propagation_cfg is None:
        propagation_cfg = {}
    if not isinstance(propagation_cfg, dict):
        raise SystemExit("Config key 'propagation' must be an object when present.")

    exclude_globs = propagation_cfg.get("digest_exclude_globs", DEFAULT_PROPAGATION_EXCLUDE_GLOBS)
    if not isinstance(exclude_globs, list) or not all(isinstance(x, str) for x in exclude_globs):
        raise SystemExit("propagation.digest_exclude_globs must be an array of strings.")
    exclude_globs = sorted(set(exclude_globs))

    navigation_cfg = cfg.get("navigation", {})
    if navigation_cfg is None:
        navigation_cfg = {}
    if not isinstance(navigation_cfg, dict):
        raise SystemExit("Config key 'navigation' must be an object when present.")

    required_root_purpose_terms = navigation_cfg.get("required_root_purpose_terms", [])
    if (
        not isinstance(required_root_purpose_terms, list)
        or not required_root_purpose_terms
        or not all(isinstance(term, str) and term.strip() for term in required_root_purpose_terms)
    ):
        raise SystemExit(
            "navigation.required_root_purpose_terms must be a non-empty array of strings."
        )
    required_root_purpose_terms = [term.strip() for term in required_root_purpose_terms]

    normalized_managed: List[dict] = []
    seen_paths = set()
    for idx, entry in enumerate(managed, start=1):
        if not isinstance(entry, dict):
            raise SystemExit(f"managed_folders[{idx}] must be an object.")

        for key in ("path", "class", "title", "purpose"):
            if key not in entry:
                raise SystemExit(f"managed_folders[{idx}] missing key: {key}")

        raw_path = str(entry["path"]).strip()
        if Path(raw_path).is_absolute():
            raise SystemExit(f"managed_folders[{idx}] path must be relative: {raw_path}")
        raw_parts = Path(raw_path).parts
        if ".." in raw_parts:
            raise SystemExit(f"managed_folders[{idx}] path cannot contain '..': {raw_path}")
        norm_path = "." if raw_path in {"", ".", "./"} else str(Path(raw_path).as_posix()).rstrip("/")
        if norm_path in seen_paths:
            raise SystemExit(f"Duplicate managed folder path: {norm_path}")
        seen_paths.add(norm_path)

        folder_class = str(entry["class"]).strip()
        if folder_class not in CLASS_DOCS:
            raise SystemExit(
                f"managed_folders[{idx}] has invalid class '{folder_class}'. "
                f"Allowed: {', '.join(sorted(CLASS_DOCS))}"
            )

        title = str(entry["title"]).strip()
        purpose = str(entry["purpose"]).strip()
        documentation_state = str(entry.get("documentation_state", "planned")).strip().lower()
        if not title:
            raise SystemExit(f"managed_folders[{idx}] title cannot be empty.")
        if not purpose:
            raise SystemExit(f"managed_folders[{idx}] purpose cannot be empty.")
        if documentation_state not in DOCUMENTATION_STATES:
            raise SystemExit(
                f"managed_folders[{idx}] has invalid documentation_state {documentation_state!r}. "
                f"Allowed: {', '.join(sorted(DOCUMENTATION_STATES))}"
            )

        resolve_managed_folder(root, norm_path)
        normalized_managed.append(
            {
                "path": norm_path,
                "class": folder_class,
                "title": title,
                "purpose": purpose,
                "documentation_state": documentation_state
            }
        )

    normalized_policy = {
        "finish_me_status": str(policy["finish_me_status"]).strip(),
        "finish_me_alert": str(policy["finish_me_alert"]).strip(),
        "update_rule": str(policy.get("update_rule", "")).strip(),
    }

    return {
        "project_name": project_name,
        "policy": normalized_policy,
        "tree": {
            "ignore_names": ignore_names,
            "root_label": root_label,
        },
        "propagation": {"digest_exclude_globs": exclude_globs},
        "navigation": {"required_root_purpose_terms": required_root_purpose_terms},
        "managed_folders": normalized_managed,
    }


def classify_path(path_str: str) -> str:
    if path_str == ".":
        return "A"
    depth = len(Path(path_str).parts)
    if depth <= 2:
        return "B"
    return "C"


def title_from_path(path_str: str) -> str:
    if path_str == ".":
        return "Project Root"
    parts = path_str.split("/")
    return " ".join(p.replace("-", " ").replace("_", " ").title() for p in parts)


def purpose_from_path(path_str: str) -> str:
    if path_str == ".":
        return "Root command center for audit-first top-down russian doll operations."
    return (
        "AUTO-GENERATED PURPOSE. FINISH ME: define ownership, interfaces, "
        "state boundaries, and compliance responsibilities for this folder."
    )


def discover_folders(root: Path, ignore_names: List[str]) -> List[str]:
    discovered = ["."]
    for dirpath, dirnames, _filenames in os.walk(root, topdown=True, followlinks=False):
        dirnames[:] = sorted([d for d in dirnames if d not in ignore_names], key=str.lower)
        cur = Path(dirpath)
        for d in dirnames:
            folder = cur / d
            rel = folder.relative_to(root).as_posix()
            discovered.append(rel)
    return sorted(set(discovered), key=lambda p: (p != ".", p))


def persist_config(root: Path, cfg: dict) -> None:
    path = root / CONFIG_NAME
    text = json.dumps(cfg, indent=2, ensure_ascii=True)
    path.write_text(text + "\n", encoding="utf-8")


def sync_managed_folders(root: Path, cfg: dict, persist: bool = True) -> Tuple[dict, List[str], List[str]]:
    ignore_names = cfg["tree"]["ignore_names"]
    discovered = discover_folders(root, ignore_names)
    existing = {entry["path"]: dict(entry) for entry in cfg["managed_folders"]}
    added: List[str] = []
    removed: List[str] = []

    for path_str in discovered:
        if path_str not in existing:
            existing[path_str] = {
                "path": path_str,
                "class": classify_path(path_str),
                "title": title_from_path(path_str),
                "purpose": purpose_from_path(path_str),
                "documentation_state": "planned",
            }
            added.append(path_str)

    for path_str in list(existing.keys()):
        if path_str not in discovered:
            removed.append(path_str)
            del existing[path_str]

    managed = [existing[k] for k in sorted(existing.keys(), key=lambda p: (p != ".", p))]
    cfg["managed_folders"] = managed

    if persist:
        persist_config(root, cfg)

    return cfg, added, removed


def ancestors_for_path(path: Path, root: Path) -> List[str]:
    rel = path.relative_to(root)
    parts = rel.parts
    ancestors = ["."]
    cur = Path(".")
    for part in parts:
        cur = cur / part
        ancestors.append(str(cur))
    return ancestors


def render_tree(
    folder: Path,
    ignore_names: Optional[List[str]] = None,
    root_label: Optional[str] = None,
) -> str:
    """Render the complete descendant tree with no architectural depth limit.

    Russian Doll's navigation contract requires every managed folder to expose
    its entire descendant topology.  This function is intentionally iterative
    so very deep trees are not constrained by Python's recursion limit.
    """
    if ignore_names is None:
        ignore_names = []
    label = root_label if root_label is not None else (folder.name if folder.name else ".")
    lines = [f"{label}/"]

    def children(cur: Path) -> List[Path]:
        items = [child for child in cur.iterdir() if child.name not in ignore_names]
        return sorted(items, key=lambda p: (p.is_file(), p.name.lower()))

    # Stack entries are (path, prefix, is_last). Push children in reverse so
    # the emitted order matches the natural sorted tree order.
    root_items = children(folder)
    stack = []
    for idx in range(len(root_items) - 1, -1, -1):
        item = root_items[idx]
        stack.append((item, "", idx == len(root_items) - 1))

    while stack:
        item, prefix, is_last = stack.pop()
        connector = "└── " if is_last else "├── "
        lines.append(f"{prefix}{connector}{item.name}{'/' if item.is_dir() else ''}")
        if item.is_dir() and not item.is_symlink():
            extension = "    " if is_last else "│   "
            child_items = children(item)
            for idx in range(len(child_items) - 1, -1, -1):
                child = child_items[idx]
                stack.append((child, prefix + extension, idx == len(child_items) - 1))

    return "\n".join(lines)


def write_if_missing(path: Path, content: str) -> None:
    if not path.exists():
        path.write_text(content, encoding="utf-8")


def write_doc(path: Path, content: str, force: bool) -> None:
    if force or not path.exists():
        path.write_text(content, encoding="utf-8")


def doc_template(name: str, rel_str: str, title: str, purpose: str, policy: dict, cls: str) -> str:
    banner = (
        f"FINISH_ME_STATUS: {policy['finish_me_status']}\n"
        f"FINISH_ME_ALERT: {policy['finish_me_alert']}\n"
    )

    if name == "README.md":
        return (
            f"# {title}\n\n"
            f"{banner}\n"
            f"Folder path: `{rel_str}`\n"
            f"Folder class: `{cls}`\n\n"
            "## Purpose\n"
            f"{purpose}\n\n"
            "## Scope\n"
            "- FINISH ME: define what belongs in this folder.\n"
            "- FINISH ME: define what must never be added here.\n\n"
            "## Ownership\n"
            "- FINISH ME: name accountable owner(s).\n"
            "- FINISH ME: define review/approval expectations.\n"
        )

    if name == "TODO_FINISH_ME.md":
        return (
            "# TODO - FINISH ME\n\n"
            f"{banner}\n"
            "## Mandatory Completion Checklist\n"
            "- [ ] implement missing logic\n"
            "- [ ] replace placeholders and dummy values\n"
            "- [ ] add tests and evidence\n"
            "- [ ] update local truth/status/evidence/handoff docs that this change affects\n"
            "- [ ] sync documentation consequences upward through ancestor chain\n"
            "- [ ] run `python3 tools/scaffold/src/documentation_audit.py`\n"
            "- [ ] run `python3 tools/scaffold/src/russian_doll_core.py refresh` then `verify`\n"
        )

    if name == "BREADCRUMB.md":
        return (
            f"# BREADCRUMB - {title}\n\n"
            f"Current folder: `{rel_str}`\n\n"
            "## Recovery Route\n"
            "1. Open local `START_HERE.md`\n"
            "2. Open nearest parent `START_HERE.md`\n"
            "3. Open project-root `SCAFFOLDING_CONTRACT.md` and `tools/scaffold/config/DOCUMENT_CONTRACTS.md` before substantive edits\n"
            "4. Continue top-down using folder workflow\n"
            "5. Propagate local truth/evidence/handoff consequences up to root docs\n"
        )

    if name == "WORKFLOW.md":
        return (
            "# WORKFLOW\n\n"
            "1. Audit: `python3 tools/scaffold/src/russian_doll_core.py doctor`\n"
            "2. Verify: `python3 tools/scaffold/src/russian_doll_core.py verify`\n"
            "3. Repair/rebuild: `python3 tools/scaffold/src/russian_doll_core.py fullpass`\n"
            "4. Implement folder changes\n"
            "5. Update local truth/evidence/handoff and ancestor summaries\n"
            "6. Run `python3 tools/scaffold/src/documentation_audit.py`\n"
            "7. Re-verify generated navigation\n"
        )

    if name == "CHECKLIST.md":
        return (
            "# CHECKLIST\n\n"
            "- [ ] Scope understood\n"
            "- [ ] Changes implemented\n"
            "- [ ] Tests executed or explicitly deferred\n"
            "- [ ] Local README/TODO/contracts reflect actual state\n"
            "- [ ] Evidence and handoff updated where applicable\n"
            "- [ ] Machine truth/control records updated where applicable\n"
            "- [ ] Docs propagated to ancestors including root\n"
            "- [ ] `python3 tools/scaffold/src/documentation_audit.py` passes\n"
            "- [ ] Russian Doll verify pass recorded\n"
        )

    if name == "EVIDENCE_LOG.md":
        return (
            "# EVIDENCE LOG\n\n"
            "Date:\n"
            "Action:\n"
            "Commands:\n"
            "Artifacts:\n"
            "Result:\n"
        )

    if name == "CHANGELOG.md":
        today = dt.date.today().isoformat()
        return (
            "# CHANGELOG\n\n"
            f"## {today}\n"
            "- initialized or upgraded by russian doll system\n"
        )

    if name == "HANDOFF.md":
        return (
            "# HANDOFF\n\n"
            "Current status:\n"
            "Last verified command/evidence:\n"
            "Known blockers/non-claims:\n"
            "Documentation updated:\n"
            "Next action:\n"
        )

    if name == "REQUIREMENTS.md":
        return (
            "# REQUIREMENTS\n\n"
            "## Functional\n"
            "- FINISH ME\n\n"
            "## Non-Functional\n"
            "- FINISH ME\n"
        )

    if name == "IMPLEMENTATION_PLAN.md":
        return (
            "# IMPLEMENTATION PLAN\n\n"
            "1. FINISH ME\n"
            "2. FINISH ME\n"
            "3. FINISH ME\n"
        )

    if name == "QA_TEST_PLAN.md":
        return (
            "# QA TEST PLAN\n\n"
            "1. Define test matrix\n"
            "2. Execute tests\n"
            "3. Capture evidence\n"
            "4. Re-run verify and record result\n"
        )

    if name == "RELEASE_GATE.md":
        return (
            "# RELEASE GATE\n\n"
            "Decision: BLOCKED\n\n"
            "Blockers:\n"
            "- FINISH ME\n"
        )

    if name == "INCIDENT_AND_ESCALATION.md":
        return (
            "# INCIDENT AND ESCALATION\n\n"
            "Sev definitions:\n"
            "- Sev1: FINISH ME\n"
            "- Sev2: FINISH ME\n\n"
            "Escalation chain:\n"
            "- FINISH ME\n"
        )

    if name == "DESIGN_TO_DOC_ALIGNMENT.md":
        return (
            "# DESIGN TO DOC ALIGNMENT\n\n"
            "Design assumptions:\n"
            "- FINISH ME\n\n"
            "Doc parity checks:\n"
            "- FINISH ME\n"
        )

    if name == "MASTER_INDEX.md":
        return (
            "# MASTER INDEX\n\n"
            "- START_HERE.md\n"
            "- README.md\n"
            "- WORKFLOW.md\n"
            "- CHECKLIST.md\n"
        )

    if name == "STATUS_DASHBOARD.md":
        return (
            "# STATUS DASHBOARD\n\n"
            "Overall: INCOMPLETE\n\n"
            "Health checks:\n"
            "- verify: pending\n"
            "- propagation: pending\n"
        )

    if name == "FILE_TREE.md":
        return "# FILE TREE\n"
    if name == "FILE_TREE.txt":
        return ""
    if name == "START_HERE.md":
        return "# START HERE\n"

    return f"# {name.replace('_', ' ').replace('.md', '')}\n"


def ensure_doc_templates(root: Path, folder: Path, entry: dict, policy: dict, force: bool = False) -> None:
    cls = entry["class"]
    docs = CLASS_DOCS[cls]
    title = entry["title"]
    purpose = entry["purpose"]
    rel = folder.relative_to(root)
    rel_str = str(rel) if str(rel) else "."
    for doc in docs:
        content = doc_template(doc, rel_str, title, purpose, policy, cls)
        write_doc(folder / doc, content, force=force)


def should_exclude_from_digest(rel_path: str, exclude_globs: List[str]) -> bool:
    rel = Path(rel_path)
    for pattern in exclude_globs:
        if rel.match(pattern):
            return True
    return False


def iter_files_for_digest(root: Path, ignore_names: List[str]) -> List[Path]:
    files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
        dirnames[:] = sorted([d for d in dirnames if d not in ignore_names], key=str.lower)
        filenames = sorted(filenames, key=str.lower)
        cur = Path(dirpath)
        for name in filenames:
            files.append(cur / name)
    return files


def digest_paths(paths: List[Path], root: Path, exclude_globs: List[str]) -> str:
    sha = hashlib.sha256()
    for path in sorted(paths, key=lambda p: p.relative_to(root).as_posix()):
        rel = path.relative_to(root).as_posix()
        if should_exclude_from_digest(rel, exclude_globs):
            continue
        sha.update(rel.encode("utf-8"))
        sha.update(b"\0")
        sha.update(path.read_bytes())
        sha.update(b"\0")
    return sha.hexdigest()


def compute_digests(root: Path, cfg: dict) -> Tuple[str, Dict[str, str]]:
    """Compute one-pass Merkle-style subtree digests for all managed folders.

    Russian Doll can manage very large/deep trees.  File bytes are therefore read
    once per digest pass rather than once for every ancestor folder.  Generated
    navigation files remain excluded by the configured propagation policy.
    """
    ignore_names = set(cfg["tree"]["ignore_names"])
    exclude_globs = cfg["propagation"]["digest_exclude_globs"]

    folder_digests_by_path: Dict[Path, str] = {}
    stack: List[Tuple[Path, bool]] = [(root, False)]

    while stack:
        folder, visited = stack.pop()
        if not visited:
            stack.append((folder, True))
            child_dirs = []
            for child in folder.iterdir():
                if child.name in ignore_names or child.is_symlink():
                    continue
                if child.is_dir():
                    child_dirs.append(child)
            for child in sorted(child_dirs, key=lambda q: q.name.lower(), reverse=True):
                stack.append((child, False))
            continue

        sha = hashlib.sha256()
        rel_folder = folder.relative_to(root).as_posix() if folder != root else "."
        sha.update(b"RUSSIAN_DOLL_SUBTREE_V2\0")
        sha.update(rel_folder.encode("utf-8"))
        sha.update(b"\0")

        children = [c for c in folder.iterdir() if c.name not in ignore_names]
        children = sorted(children, key=lambda q: (q.is_file(), q.name.lower()))
        for child in children:
            if child.is_symlink():
                # Preserve the link target as local filesystem evidence without following it.
                rel = child.relative_to(root).as_posix()
                sha.update(b"LINK\0" + rel.encode("utf-8") + b"\0")
                try:
                    sha.update(os.readlink(child).encode("utf-8"))
                except OSError:
                    sha.update(b"<unreadable-link>")
                sha.update(b"\0")
                continue

            if child.is_dir():
                digest = folder_digests_by_path[child]
                sha.update(b"DIR\0" + child.name.encode("utf-8") + b"\0")
                sha.update(digest.encode("ascii"))
                sha.update(b"\0")
                continue

            if child.is_file():
                rel = child.relative_to(root).as_posix()
                if should_exclude_from_digest(rel, exclude_globs):
                    continue
                sha.update(b"FILE\0" + rel.encode("utf-8") + b"\0")
                with child.open("rb") as handle:
                    while True:
                        block = handle.read(1024 * 1024)
                        if not block:
                            break
                        sha.update(block)
                sha.update(b"\0")

        folder_digests_by_path[folder] = sha.hexdigest()

    folder_digests: Dict[str, str] = {}
    for entry in cfg["managed_folders"]:
        folder = resolve_managed_folder(root, entry["path"])
        folder_digests[entry["path"]] = folder_digests_by_path[folder]

    return folder_digests_by_path[root], folder_digests


def render_start_here(
    root: Path,
    folder: Path,
    entry: dict,
    policy: dict,
    tree: str,
    project_digest: str,
    folder_digest: str,
    generated_at: str,
) -> str:
    rel = folder.relative_to(root)
    rel_str = str(rel) if str(rel) else "."
    required = CLASS_DOCS[entry["class"]]
    ancestors = ancestors_for_path(folder, root)
    ancestor_lines = "\n".join([f"- `{a}`" for a in ancestors])

    req_lines = "\n".join([f"- `{d}`" for d in required])

    return (
        f"# START_HERE - {entry['title']}\n\n"
        f"FINISH_ME_STATUS: {policy['finish_me_status']}\n"
        f"FINISH_ME_ALERT: {policy['finish_me_alert']}\n\n"
        f"Folder class: `{entry['class']}`\n"
        f"Folder path: `{rel_str}`\n"
        f"Documentation state: `{entry.get('documentation_state', 'planned')}`\n\n"
        f"Purpose:\n{entry['purpose']}\n\n"
        f"System version: `{SYSTEM_VERSION}`\n\n"
        "Propagation contract:\n"
        f"- Project digest: `{project_digest}`\n"
        f"- Folder subtree digest: `{folder_digest}`\n"
        f"- Propagated at UTC: `{generated_at}`\n"
        "- Rule: any file change requires regeneration so root START_HERE digest stays current\n\n"
        "Command quickstart:\n"
        "1. `python3 tools/scaffold/src/russian_doll_core.py sync`\n"
        "2. `python3 tools/scaffold/src/russian_doll_core.py scaffold`\n"
        "3. `python3 tools/scaffold/src/russian_doll_core.py refresh`\n"
        "4. `python3 tools/scaffold/src/russian_doll_core.py verify`\n"
        "5. `python3 tools/scaffold/src/russian_doll_core.py doctor`\n"
        "6. `python3 tools/scaffold/src/russian_doll_core.py fullpass`\n"
        "7. `python3 tools/scaffold/src/russian_doll_core.py upgrade`\n"
        "8. Open `tools/scaffold/README.md` for the Russian Doll V5 tool map\n\n"
        "Mandatory first actions:\n"
        "1. Open this file\n"
        "2. Open local BREADCRUMB.md\n"
        "3. Open local TODO_FINISH_ME.md\n"
        "4. Follow WORKFLOW.md if present\n"
        "5. Sync docs upward after changes\n\n"
        "Audit-first chain cycle:\n"
        "1. audit current folder state first\n"
        "2. rebuild or normalize from top down\n"
        "3. every substantively changed folder must update its russian-doll chain docs\n"
        "4. continue downward and repeat\n\n"
        "<!-- BEGIN_DOCUMENTATION_DUTY -->\n"
        "Documentation duty — standing rule:\n"
        "- Read local START_HERE/BREADCRUMB/TODO plus relevant contracts before substantive edits.\n"
        "- After substantive work, update the local human-written docs that own changed truth: README/TODO and, for Class A/B scopes, evidence/changelog/handoff/requirements as applicable.\n"
        "- Propagate changed status, evidence, blockers, and non-claims to the nearest Class B/A ancestors and project-root truth/control documents.\n"
        "- Planned scaffold may remain compact, but activated behavior must not remain described as merely planned. Never turn a plan, folder name, or green navigation check into a product claim.\n"
        "- Run `python3 tools/scaffold/src/documentation_audit.py`, then Russian Doll refresh/verify before handoff.\n"
        "- Project-root `DOCUMENTATION_DISCIPLINE.md` is the authoritative documentation contract.\n"
        "<!-- END_DOCUMENTATION_DUTY -->\n\n"
        "Required docs in this folder:\n"
        f"{req_lines}\n\n"
        "Ancestor chain (for upward propagation):\n"
        f"{ancestor_lines}\n\n"
        f"{TREE_BEGIN}\n"
        "```text\n"
        f"{tree}\n"
        "```\n"
        f"{TREE_END}\n"
    )


def file_inventory(folder: Path, ignore_names: List[str]) -> str:
    all_paths = []
    for dirpath, dirnames, filenames in os.walk(folder, topdown=True, followlinks=False):
        dirnames[:] = sorted([d for d in dirnames if d not in ignore_names], key=str.lower)
        filenames = sorted([f for f in filenames if f not in ignore_names], key=str.lower)

        cur = Path(dirpath)
        for d in dirnames:
            rel = (cur / d).relative_to(folder)
            all_paths.append(f"{rel}/")
        for f in filenames:
            rel = (cur / f).relative_to(folder)
            all_paths.append(str(rel))
    return "\n".join(all_paths) + "\n"


def render_file_tree(tree: str, inventory: str, generated_at: str) -> Tuple[str, str]:
    return (
        f"# FILE TREE\n\nGenerated at UTC: `{generated_at}`\n\n```text\n{tree}\n```\n",
        inventory,
    )


def render_manifest(
    cfg: dict,
    project_digest: str,
    folder_digests: Dict[str, str],
    generated_at: str,
) -> str:
    lines = [
        "# PROPAGATION MANIFEST",
        "",
        f"- Generated at UTC: `{generated_at}`",
        f"- System version: `{SYSTEM_VERSION}`",
        f"- Project digest: `{project_digest}`",
        f"- Managed folders: `{len(cfg['managed_folders'])}`",
        "",
        "## Folder Digests",
        "",
    ]
    for entry in cfg["managed_folders"]:
        path_str = entry["path"]
        lines.append(f"- `{path_str}` -> `{folder_digests.get(path_str, '')}`")
    lines.append("")
    lines.append("## Contract")
    lines.append("")
    lines.append("- No folder may exist outside managed_folders.")
    lines.append("- Any implementation/doc change requires regeneration and root digest update.")
    lines.append("")
    return "\n".join(lines)


def write_generated(
    root: Path,
    cfg: dict,
    project_digest: str,
    folder_digests: Dict[str, str],
    generated_at: str,
) -> None:
    policy = cfg["policy"]
    ignore_names = cfg["tree"]["ignore_names"]

    (root / ROOT_MANIFEST_PATH).write_text(
        render_manifest(cfg, project_digest, folder_digests, generated_at),
        encoding="utf-8",
    )

    for entry in cfg["managed_folders"]:
        folder = resolve_managed_folder(root, entry["path"])
        root_label = cfg["tree"]["root_label"] if entry["path"] == "." else None
        tree = render_tree(
            folder,
            ignore_names=ignore_names,
            root_label=root_label,
        )
        start_here = render_start_here(
            root,
            folder,
            entry,
            policy,
            tree=tree,
            project_digest=project_digest,
            folder_digest=folder_digests[entry["path"]],
            generated_at=generated_at,
        )
        file_tree_md, file_tree_txt = render_file_tree(
            tree,
            file_inventory(folder, ignore_names),
            generated_at,
        )
        (folder / "START_HERE.md").write_text(start_here, encoding="utf-8")
        (folder / "FILE_TREE.md").write_text(file_tree_md, encoding="utf-8")
        (folder / "FILE_TREE.txt").write_text(file_tree_txt, encoding="utf-8")


def scaffold_or_refresh(root: Path, cfg: dict, make_missing: bool, rewrite_docs: bool = False) -> dict:
    cfg, added, removed = sync_managed_folders(root, cfg, persist=True)
    if added:
        print(f"SYNC added folders: {len(added)}")
    if removed:
        print(f"SYNC removed stale folders: {len(removed)}")

    policy = cfg["policy"]
    generated_at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')

    for entry in cfg["managed_folders"]:
        folder = resolve_managed_folder(root, entry["path"])
        folder.mkdir(parents=True, exist_ok=True)

        if make_missing:
            ensure_doc_templates(root, folder, entry, policy, force=False)
        if rewrite_docs:
            ensure_doc_templates(root, folder, entry, policy, force=True)

    project_digest, folder_digests = compute_digests(root, cfg)
    write_generated(root, cfg, project_digest, folder_digests, generated_at)

    return cfg


def generated_timestamp(text: str, prefix: str) -> Optional[str]:
    match = re.search(rf"^{re.escape(prefix)}`([^`]+)`$", text, flags=re.MULTILINE)
    return match.group(1) if match else None


def note_generated_mismatch(path: Path, expected: str, actual: str, root: Path, issues: List[str]) -> None:
    if actual != expected:
        issues.append(f"{path.relative_to(root)} differs from canonical generated content")


def verify(root: Path, cfg: dict) -> Tuple[int, List[str], List[str], List[str], List[str], List[str], List[str]]:
    missing: List[str] = []
    bad_start: List[str] = []
    unmanaged: List[str] = []
    bad_propagation: List[str] = []
    generated_mismatches: List[str] = []
    navigation_contract_issues: List[str] = []

    discovered = discover_folders(root, cfg["tree"]["ignore_names"])
    managed_set = {e["path"] for e in cfg["managed_folders"]}
    for p in discovered:
        if p not in managed_set:
            unmanaged.append(p)

    project_digest, folder_digests = compute_digests(root, cfg)
    policy = cfg["policy"]
    ignore_names = cfg["tree"]["ignore_names"]

    for entry in cfg["managed_folders"]:
        folder = resolve_managed_folder(root, entry["path"])
        required = CLASS_DOCS[entry["class"]]

        for doc in required:
            if not (folder / doc).exists():
                missing.append(f"{entry['path']}/{doc}")

        start = folder / "START_HERE.md"
        if start.exists():
            text = start.read_text(encoding="utf-8")
            marker_errors = []
            required_tokens = [
                "FINISH_ME_STATUS:",
                "FINISH_ME_ALERT:",
                "System version:",
                "Propagation contract:",
                "Command quickstart:",
                "python3 tools/scaffold/src/russian_doll_core.py sync",
                "python3 tools/scaffold/src/russian_doll_core.py doctor",
                "python3 tools/scaffold/src/russian_doll_core.py fullpass",
                "python3 tools/scaffold/src/russian_doll_core.py upgrade",
                "Required docs in this folder:",
                TREE_BEGIN,
                TREE_END,
            ]
            for token in required_tokens:
                if token not in text:
                    marker_errors.append(token)
            if marker_errors:
                bad_start.append(
                    f"{start.relative_to(root)} missing tokens: {', '.join(marker_errors)}"
                )
            expected_project = f"Project digest: `{project_digest}`"
            if expected_project not in text:
                bad_propagation.append(
                    f"{start.relative_to(root)} stale project digest (expected {project_digest})"
                )
            expected_folder = f"Folder subtree digest: `{folder_digests[entry['path']]}`"
            if expected_folder not in text:
                bad_propagation.append(
                    f"{start.relative_to(root)} stale folder digest (expected {folder_digests[entry['path']]})"
                )

            start_timestamp = generated_timestamp(text, "- Propagated at UTC: ")
            if start_timestamp is None:
                generated_mismatches.append(
                    f"{start.relative_to(root)} missing canonical propagation timestamp"
                )
            else:
                root_label = cfg["tree"]["root_label"] if entry["path"] == "." else None
                tree = render_tree(
                    folder,
                    ignore_names=ignore_names,
                    root_label=root_label,
                )
                expected_start = render_start_here(
                    root,
                    folder,
                    entry,
                    policy,
                    tree=tree,
                    project_digest=project_digest,
                    folder_digest=folder_digests[entry["path"]],
                    generated_at=start_timestamp,
                )
                note_generated_mismatch(start, expected_start, text, root, generated_mismatches)
        else:
            bad_start.append(str(start.relative_to(root)))

        tree = render_tree(
            folder,
            ignore_names=ignore_names,
            root_label=cfg["tree"]["root_label"] if entry["path"] == "." else None,
        )
        inventory = file_inventory(folder, ignore_names)
        file_tree_md = folder / "FILE_TREE.md"
        if file_tree_md.exists():
            file_tree_md_text = file_tree_md.read_text(encoding="utf-8")
            tree_timestamp = generated_timestamp(file_tree_md_text, "Generated at UTC: ")
            if tree_timestamp is None:
                generated_mismatches.append(
                    f"{file_tree_md.relative_to(root)} missing canonical generation timestamp"
                )
            else:
                expected_md, _expected_txt = render_file_tree(tree, inventory, tree_timestamp)
                note_generated_mismatch(
                    file_tree_md,
                    expected_md,
                    file_tree_md_text,
                    root,
                    generated_mismatches,
                )

        file_tree_txt = folder / "FILE_TREE.txt"
        if file_tree_txt.exists():
            _expected_md, expected_txt = render_file_tree(tree, inventory, "unused")
            note_generated_mismatch(
                file_tree_txt,
                expected_txt,
                file_tree_txt.read_text(encoding="utf-8"),
                root,
                generated_mismatches,
            )

    manifest = root / ROOT_MANIFEST_PATH
    if manifest.exists():
        manifest_text = manifest.read_text(encoding="utf-8")
        manifest_timestamp = generated_timestamp(manifest_text, "- Generated at UTC: ")
        if manifest_timestamp is None:
            generated_mismatches.append(
                f"{ROOT_MANIFEST_PATH} missing canonical generation timestamp"
            )
        else:
            expected_manifest = render_manifest(
                cfg, project_digest, folder_digests, manifest_timestamp
            )
            note_generated_mismatch(
                manifest, expected_manifest, manifest_text, root, generated_mismatches
            )
    else:
        missing.append(ROOT_MANIFEST_PATH)

    root_entry = next(entry for entry in cfg["managed_folders"] if entry["path"] == ".")
    root_purpose = root_entry["purpose"].casefold()
    for term in cfg["navigation"]["required_root_purpose_terms"]:
        if term.casefold() not in root_purpose:
            navigation_contract_issues.append(
                f"russian_doll_config.json root purpose lacks required term: {term!r}"
            )

    print("VERIFY REPORT")
    print("============")
    print(f"Managed folders: {len(cfg['managed_folders'])}")
    print(f"Unmanaged folders: {len(unmanaged)}")
    print(f"Missing docs: {len(missing)}")
    print(f"START_HERE marker issues: {len(bad_start)}")
    print(f"Propagation digest issues: {len(bad_propagation)}")
    print(f"Generated navigation mismatches: {len(generated_mismatches)}")
    print(f"Navigation contract issues: {len(navigation_contract_issues)}")

    if unmanaged:
        print("\nUnmanaged folders:")
        for item in unmanaged:
            print(f"- {item}")

    if missing:
        print("\nMissing:")
        for item in missing:
            print(f"- {item}")

    if bad_start:
        print("\nSTART_HERE issues:")
        for item in bad_start:
            print(f"- {item}")

    if bad_propagation:
        print("\nPropagation issues:")
        for item in bad_propagation:
            print(f"- {item}")

    if generated_mismatches:
        print("\nGenerated navigation mismatches:")
        for item in generated_mismatches:
            print(f"- {item}")

    if navigation_contract_issues:
        print("\nNavigation contract issues:")
        for item in navigation_contract_issues:
            print(f"- {item}")

    exit_code = 1 if (
        missing
        or bad_start
        or unmanaged
        or bad_propagation
        or generated_mismatches
        or navigation_contract_issues
    ) else 0
    return (
        exit_code,
        missing,
        bad_start,
        unmanaged,
        bad_propagation,
        generated_mismatches,
        navigation_contract_issues,
    )


def write_report(
    root: Path,
    cfg: dict,
    missing: List[str],
    bad_start: List[str],
    unmanaged: List[str],
    bad_propagation: List[str],
    generated_mismatches: List[str],
    navigation_contract_issues: List[str],
    out_path: Path,
) -> None:
    timestamp = dt.datetime.now().isoformat()
    lines = [
        "# Russian Doll Verify Report",
        "",
        f"- Timestamp: `{timestamp}`",
        f"- System version: `{SYSTEM_VERSION}`",
        f"- Root: `{root}`",
        f"- Managed folders: `{len(cfg['managed_folders'])}`",
        f"- Unmanaged folders: `{len(unmanaged)}`",
        f"- Missing docs: `{len(missing)}`",
        f"- START_HERE issues: `{len(bad_start)}`",
        f"- Propagation issues: `{len(bad_propagation)}`",
        f"- Generated navigation mismatches: `{len(generated_mismatches)}`",
        f"- Navigation contract issues: `{len(navigation_contract_issues)}`",
        "",
    ]
    if unmanaged:
        lines.append("## Unmanaged Folders")
        lines.append("")
        lines.extend([f"- `{u}`" for u in unmanaged])
        lines.append("")
    if missing:
        lines.append("## Missing Docs")
        lines.append("")
        lines.extend([f"- `{m}`" for m in missing])
        lines.append("")
    if bad_start:
        lines.append("## START_HERE Issues")
        lines.append("")
        lines.extend([f"- `{b}`" for b in bad_start])
        lines.append("")
    if bad_propagation:
        lines.append("## Propagation Issues")
        lines.append("")
        lines.extend([f"- `{p}`" for p in bad_propagation])
        lines.append("")
    if generated_mismatches:
        lines.append("## Generated Navigation Mismatches")
        lines.append("")
        lines.extend([f"- `{item}`" for item in generated_mismatches])
        lines.append("")
    if navigation_contract_issues:
        lines.append("## Navigation Contract Issues")
        lines.append("")
        lines.extend([f"- `{item}`" for item in navigation_contract_issues])
        lines.append("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def doctor(root: Path, cfg: dict) -> int:
    discovered = discover_folders(root, cfg["tree"]["ignore_names"])
    managed = {entry["path"] for entry in cfg["managed_folders"]}
    unmanaged = sorted([p for p in discovered if p not in managed])

    print("DOCTOR REPORT")
    print("=============")
    print(f"Timestamp: {dt.datetime.now().isoformat()}")
    print(f"System version: {SYSTEM_VERSION}")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Root: {root}")
    print(f"Config: {root / CONFIG_NAME}")
    print(f"Project: {cfg['project_name']}")
    print(f"Managed folders: {len(cfg['managed_folders'])}")
    print(f"Discovered folders: {len(discovered)}")
    print(f"Unmanaged folders: {len(unmanaged)}")
    print("Tree rendering depth: unbounded (complete descendant topology)")
    print(f"Published root label: {cfg['tree']['root_label']}")
    print(
        "Required root-purpose terms: "
        + ", ".join(cfg["navigation"]["required_root_purpose_terms"])
    )
    print(f"Ignored names: {', '.join(cfg['tree']['ignore_names'])}")
    print(f"Digest excludes: {', '.join(cfg['propagation']['digest_exclude_globs'])}")
    if unmanaged:
        print("Unmanaged list:")
        for p in unmanaged:
            print(f"- {p}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command",
        choices=["sync", "scaffold", "refresh", "verify", "audit", "doctor", "fullpass", "upgrade"]
    )
    parser.add_argument("--root", default=".", help="Project root (contains russian_doll_config.json)")
    parser.add_argument(
        "--report",
        default="",
        help="Optional markdown report output path for verify/audit/fullpass."
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    cfg = normalize_config(root, load_config(root))

    if args.command == "sync":
        cfg, added, removed = sync_managed_folders(root, cfg, persist=True)
        print("SYNC REPORT")
        print("===========")
        print(f"Managed folders: {len(cfg['managed_folders'])}")
        print(f"Added: {len(added)}")
        print(f"Removed stale: {len(removed)}")
        if added:
            for p in added:
                print(f"+ {p}")
        if removed:
            for p in removed:
                print(f"- {p}")
        return 0

    if args.command == "scaffold":
        scaffold_or_refresh(root, cfg, make_missing=True, rewrite_docs=False)
        print("Scaffold complete.")
        return 0
    if args.command == "refresh":
        scaffold_or_refresh(root, cfg, make_missing=False, rewrite_docs=False)
        print("Refresh complete.")
        return 0
    if args.command == "doctor":
        return doctor(root, cfg)
    if args.command in {"verify", "audit"}:
        (
            exit_code,
            missing,
            bad_start,
            unmanaged,
            bad_propagation,
            generated_mismatches,
            navigation_contract_issues,
        ) = verify(root, cfg)
        if args.report:
            write_report(
                root,
                cfg,
                missing,
                bad_start,
                unmanaged,
                bad_propagation,
                generated_mismatches,
                navigation_contract_issues,
                Path(args.report),
            )
            print(f"Report written: {Path(args.report)}")
        return exit_code
    if args.command == "fullpass":
        cfg = scaffold_or_refresh(root, cfg, make_missing=True, rewrite_docs=False)
        cfg = scaffold_or_refresh(root, cfg, make_missing=False, rewrite_docs=False)
        (
            exit_code,
            missing,
            bad_start,
            unmanaged,
            bad_propagation,
            generated_mismatches,
            navigation_contract_issues,
        ) = verify(root, cfg)
        if args.report:
            write_report(
                root,
                cfg,
                missing,
                bad_start,
                unmanaged,
                bad_propagation,
                generated_mismatches,
                navigation_contract_issues,
                Path(args.report),
            )
            print(f"Report written: {Path(args.report)}")
        return exit_code
    if args.command == "upgrade":
        cfg = scaffold_or_refresh(root, cfg, make_missing=True, rewrite_docs=True)
        cfg = scaffold_or_refresh(root, cfg, make_missing=False, rewrite_docs=False)
        (
            exit_code,
            missing,
            bad_start,
            unmanaged,
            bad_propagation,
            generated_mismatches,
            navigation_contract_issues,
        ) = verify(root, cfg)
        if args.report:
            write_report(
                root,
                cfg,
                missing,
                bad_start,
                unmanaged,
                bad_propagation,
                generated_mismatches,
                navigation_contract_issues,
                Path(args.report),
            )
            print(f"Report written: {Path(args.report)}")
        return exit_code

    return 0


if __name__ == "__main__":
    sys.exit(main())
