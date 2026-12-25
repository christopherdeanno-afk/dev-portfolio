from __future__ import annotations

import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = ROOT / "51_PRODUCT_SOURCE" / "src" / "conversation_foundry"
PROHIBITED_IMPORT_ROOTS = {
    "anthropic",
    "cohere",
    "google.generativeai",
    "langchain",
    "llama_cpp",
    "openai",
    "sentence_transformers",
    "torch",
    "transformers",
}


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


class CurrentNoAIRuntimeSurfaceTests(unittest.TestCase):
    def test_current_product_source_has_no_known_ai_runtime_imports(self) -> None:
        findings: list[str] = []
        for path in SOURCE_ROOT.rglob("*.py"):
            for module in imported_modules(path):
                if any(
                    module == prohibited or module.startswith(prohibited + ".")
                    for prohibited in PROHIBITED_IMPORT_ROOTS
                ):
                    findings.append(f"{path.relative_to(ROOT)} -> {module}")
        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
