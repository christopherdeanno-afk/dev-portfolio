"""Bounded program identification for the first implementation slice."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

from .errors import UnsupportedProgram


def identify_program(path: Path) -> dict[str, Any]:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=path.name)
    imports_argparse = False
    imports: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
                if alias.name == "argparse":
                    imports_argparse = True
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            imports.append(module)
            if module == "argparse" and any(alias.name == "ArgumentParser" for alias in node.names):
                imports_argparse = True
    if not imports_argparse:
        raise UnsupportedProgram("The first bounded slice requires a statically visible argparse import.")
    return {
        "language": "python",
        "language_evidence": [f"extension:{path.suffix}", "ast:python_parse_success"],
        "framework": "argparse",
        "framework_evidence": ["ast:argparse_import"],
        "application_shape": "command_line_application",
        "entrypoint": path.name,
        "source_file_count": 1,
        "imports_observed": sorted(set(imports)),
        "operating_system_boundary": "linux_tested_posix_expected",
        "runtime_requirement": ">=3.10",
    }
