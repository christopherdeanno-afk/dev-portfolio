"""Static entry-point identification for bounded Python source and wheel-layout projects."""

from __future__ import annotations

import ast
import configparser
import email.parser
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 uses the compatible tomli backport.
    import tomli as tomllib

from .errors import UnsupportedProgram


def _resolve_module(root: Path, module: str) -> tuple[Path, str]:
    relative = Path(*module.split("."))
    candidates = [
        (root / f"{relative}.py", "."),
        (root / relative / "__main__.py", "."),
        (root / relative / "__init__.py", "."),
        (root / "src" / f"{relative}.py", "src"),
        (root / "src" / relative / "__main__.py", "src"),
        (root / "src" / relative / "__init__.py", "src"),
    ]
    matches = [(path, pythonpath) for path, pythonpath in candidates if path.is_file()]
    if len(matches) != 1:
        raise UnsupportedProgram(
            "Unable to resolve exactly one source file for the declared Python module.",
            details={"module": module, "matches": [str(path.relative_to(root)) for path, _ in matches]},
        )
    return matches[0]


def _pyproject_scripts(root: Path) -> list[dict[str, Any]]:
    path = root / "pyproject.toml"
    if not path.is_file():
        return []
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise UnsupportedProgram(f"pyproject.toml is unreadable: {exc}") from exc
    project = data.get("project", {}) if isinstance(data.get("project"), dict) else {}
    scripts = project.get("scripts", {})
    if not isinstance(scripts, dict):
        raise UnsupportedProgram("[project.scripts] must be a table.")
    dependencies = project.get("dependencies", [])
    if not isinstance(dependencies, list) or not all(isinstance(item, str) for item in dependencies):
        dependencies = []
    return [
        {
            "name": str(name),
            "target": str(target),
            "source": "pyproject.toml:[project.scripts]",
            "distribution": {
                "name": str(project.get("name") or root.name),
                "version": str(project.get("version") or "unknown"),
                "requires_python": project.get("requires-python"),
                "requires_dist": dependencies,
                "layout": "source_project",
            },
        }
        for name, target in scripts.items()
    ]


def _setup_cfg_scripts(root: Path) -> list[dict[str, Any]]:
    path = root / "setup.cfg"
    if not path.is_file():
        return []
    parser = configparser.ConfigParser()
    try:
        parser.read(path, encoding="utf-8")
    except configparser.Error as exc:
        raise UnsupportedProgram(f"setup.cfg is unreadable: {exc}") from exc
    section = "options.entry_points"
    if not parser.has_section(section) or not parser.has_option(section, "console_scripts"):
        return []
    metadata = parser["metadata"] if parser.has_section("metadata") else {}
    options = parser["options"] if parser.has_section("options") else {}
    requires = [line.strip() for line in str(options.get("install_requires", "")).splitlines() if line.strip()]
    results: list[dict[str, Any]] = []
    for raw in parser.get(section, "console_scripts").splitlines():
        line = raw.strip()
        if not line:
            continue
        if "=" not in line:
            raise UnsupportedProgram("Malformed setup.cfg console_scripts entry.", details={"entry": line})
        name, target = line.split("=", 1)
        results.append({
            "name": name.strip(),
            "target": target.strip(),
            "source": "setup.cfg:[options.entry_points]",
            "distribution": {
                "name": str(metadata.get("name") or root.name),
                "version": str(metadata.get("version") or "unknown"),
                "requires_python": options.get("python_requires"),
                "requires_dist": requires,
                "layout": "source_project",
            },
        })
    return results


def _static_value(node: ast.AST, env: dict[str, Any]) -> Any:
    if isinstance(node, ast.Name):
        if node.id in env:
            return env[node.id]
        raise ValueError(node.id)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        values = [_static_value(item, env) for item in node.elts]
        return values if isinstance(node, ast.List) else tuple(values) if isinstance(node, ast.Tuple) else set(values)
    if isinstance(node, ast.Dict):
        return {_static_value(k, env): _static_value(v, env) for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return _static_value(node.left, env) + _static_value(node.right, env)
    raise ValueError(type(node).__name__)


def _setup_py_scripts(root: Path) -> list[dict[str, Any]]:
    """Extract literal console_scripts from setup.py without importing or executing it."""
    path = root / "setup.py"
    if not path.is_file():
        return []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename="setup.py")
    except (OSError, UnicodeDecodeError, SyntaxError) as exc:
        raise UnsupportedProgram(f"setup.py is unreadable: {exc}") from exc
    env: dict[str, Any] = {}
    for statement in tree.body:
        if isinstance(statement, ast.Assign) and len(statement.targets) == 1 and isinstance(statement.targets[0], ast.Name):
            try:
                env[statement.targets[0].id] = _static_value(statement.value, env)
            except ValueError:
                pass
    setup_calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and ((isinstance(node.func, ast.Name) and node.func.id == "setup") or (isinstance(node.func, ast.Attribute) and node.func.attr == "setup"))]
    if not setup_calls:
        return []
    if len(setup_calls) != 1:
        raise UnsupportedProgram("setup.py contains multiple setup() calls; entry points are ambiguous.")
    values: dict[str, Any] = {}
    for keyword in setup_calls[0].keywords:
        if keyword.arg in {"name", "version", "python_requires", "install_requires", "entry_points"}:
            try:
                values[keyword.arg] = _static_value(keyword.value, env)
            except ValueError:
                if keyword.arg == "entry_points":
                    raise UnsupportedProgram("setup.py console entry points must be statically literal.")
    entry_points = values.get("entry_points", {})
    if not isinstance(entry_points, dict):
        return []
    block = entry_points.get("console_scripts", [])
    if not isinstance(block, (list, tuple)) or not all(isinstance(item, str) for item in block):
        raise UnsupportedProgram("setup.py console_scripts must be a literal string list.")
    requires = values.get("install_requires", [])
    if not isinstance(requires, (list, tuple)):
        requires = []
    results: list[dict[str, Any]] = []
    for line in block:
        if "=" not in line:
            raise UnsupportedProgram("Malformed setup.py console_scripts entry.", details={"entry": line})
        name, target = line.split("=", 1)
        results.append({
            "name": name.strip(),
            "target": target.strip(),
            "source": "setup.py:entry_points.console_scripts",
            "distribution": {
                "name": str(values.get("name") or root.name),
                "version": str(values.get("version") or "unknown"),
                "requires_python": values.get("python_requires"),
                "requires_dist": list(requires),
                "layout": "source_project",
            },
        })
    return results


def _dist_info_scripts(root: Path) -> list[dict[str, Any]]:
    """Recognize an unpacked wheel / installed-distribution layout."""
    dist_infos = sorted(path for path in root.glob("*.dist-info") if path.is_dir())
    results: list[dict[str, Any]] = []
    for dist_info in dist_infos:
        metadata_path = dist_info / "METADATA"
        entry_path = dist_info / "entry_points.txt"
        if not entry_path.is_file():
            continue
        metadata: dict[str, Any] = {
            "name": dist_info.name.rsplit(".dist-info", 1)[0],
            "version": "unknown",
            "requires_python": None,
            "requires_dist": [],
            "license": None,
            "layout": "wheel_distribution",
            "dist_info": dist_info.name,
        }
        if metadata_path.is_file():
            message = email.parser.Parser().parsestr(metadata_path.read_text(encoding="utf-8", errors="replace"))
            metadata.update({
                "name": message.get("Name") or metadata["name"],
                "version": message.get("Version") or "unknown",
                "requires_python": message.get("Requires-Python"),
                "requires_dist": message.get_all("Requires-Dist", []),
                "license": message.get("License") or message.get("License-Expression"),
            })
        parser = configparser.ConfigParser()
        try:
            parser.read(entry_path, encoding="utf-8")
        except configparser.Error as exc:
            raise UnsupportedProgram(f"Wheel entry_points.txt is unreadable: {exc}") from exc
        if not parser.has_section("console_scripts"):
            continue
        for name, target in parser.items("console_scripts"):
            results.append({
                "name": name.strip(),
                "target": target.strip(),
                "source": f"{dist_info.name}/entry_points.txt:[console_scripts]",
                "distribution": dict(metadata),
            })
    return results


def _choose_script(scripts: list[dict[str, Any]], requested: str | None) -> dict[str, Any]:
    if requested:
        matches = [item for item in scripts if item["name"] == requested]
        if len(matches) != 1:
            raise UnsupportedProgram(
                "Requested console entry point was not found uniquely.",
                details={"requested": requested, "available_entry_points": [item["name"] for item in scripts]},
            )
        return matches[0]
    if len(scripts) != 1:
        raise UnsupportedProgram(
            "Project exposes multiple or no declared console entry points; choose one explicitly with --entry-point.",
            details={"entry_points": [{"name": item["name"], "target": item["target"], "source": item["source"]} for item in scripts], "selection_required": len(scripts) > 1},
        )
    return scripts[0]


def identify_project(root: Path, *, entry_point: str | None = None) -> dict[str, Any]:
    root = root.resolve()
    scripts = _pyproject_scripts(root) + _setup_cfg_scripts(root) + _setup_py_scripts(root) + _dist_info_scripts(root)
    # Duplicate metadata representations can describe the same command. Canonicalize exact pairs.
    unique: dict[tuple[str, str], dict[str, Any]] = {}
    for item in scripts:
        unique.setdefault((item["name"], item["target"]), item)
    scripts = list(unique.values())
    if scripts:
        selected = _choose_script(scripts, entry_point)
        command_name, target = selected["name"], selected["target"]
        target = target.split("[", 1)[0].strip()
        if ":" not in target:
            raise UnsupportedProgram("Console entry point must use module:callable syntax.", details={"target": target})
        module, callable_name = (part.strip() for part in target.split(":", 1))
        if not module or not callable_name or "." in callable_name:
            raise UnsupportedProgram("The bounded lane supports one top-level console callable.", details={"target": target})
        entry_file, pythonpath_root = _resolve_module(root, module)
        distribution = selected.get("distribution", {})
        return {
            "language": "python",
            "framework": "argparse",
            "application_shape": "project_command_line_application",
            "entrypoint_source": str(entry_file.relative_to(root)),
            "launch": {
                "kind": "console_script_callable",
                "display_command": command_name,
                "module": module,
                "callable": callable_name,
                "pythonpath_root": pythonpath_root,
            },
            "entry_point_catalog": [{"name": item["name"], "target": item["target"], "source": item["source"]} for item in scripts],
            "selected_entry_point_source": selected["source"],
            "distribution": distribution,
            "dependency_contract": {
                "mode": "host_environment_required" if distribution.get("requires_dist") else "standard_library_or_self_contained",
                "requires_python": distribution.get("requires_python"),
                "requires_dist": list(distribution.get("requires_dist") or []),
                "bundled_by_wrapper": False,
            },
            "evidence": [f"project_metadata:{selected['source']}", f"module_resolved:{entry_file.relative_to(root)}"],
            "operating_system_boundary": "linux_tested_posix_expected",
            "runtime_requirement": str(distribution.get("requires_python") or ">=3.10"),
        }

    if entry_point:
        raise UnsupportedProgram("--entry-point was supplied but the project has no declared console scripts.", details={"requested": entry_point})
    main_files = [
        path for path in sorted(root.rglob("__main__.py"))
        if not any(part in {"tests", "test", ".venv", "venv", "__pycache__"} for part in path.relative_to(root).parts)
    ]
    if len(main_files) != 1:
        raise UnsupportedProgram(
            "The bounded lane requires one declared console script or exactly one package __main__.py.",
            details={"main_files": [str(path.relative_to(root)) for path in main_files]},
        )
    entry_file = main_files[0]
    relative = entry_file.relative_to(root)
    if relative.parts[0] == "src":
        pythonpath_root = "src"
        module_parts = relative.parts[1:-1]
    else:
        pythonpath_root = "."
        module_parts = relative.parts[:-1]
    if not module_parts:
        raise UnsupportedProgram("A root-level __main__.py is outside the bounded module boundary.")
    module = ".".join(module_parts)
    return {
        "language": "python",
        "framework": "argparse",
        "application_shape": "project_command_line_application",
        "entrypoint_source": str(relative),
        "launch": {
            "kind": "python_module",
            "display_command": module,
            "module": module,
            "pythonpath_root": pythonpath_root,
        },
        "entry_point_catalog": [],
        "selected_entry_point_source": "filesystem:single_package_main",
        "distribution": {"name": module, "version": "unknown", "layout": "source_project"},
        "dependency_contract": {"mode": "unknown_host_environment", "requires_python": None, "requires_dist": [], "bundled_by_wrapper": False},
        "evidence": ["filesystem:single_package_main", f"module_resolved:{relative}"],
        "operating_system_boundary": "linux_tested_posix_expected",
        "runtime_requirement": ">=3.10",
    }
