# FILE: app/rag/retriever.py
```
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import List

from openai import OpenAI

from app.agents.rag_reranker import rerank_chunks
from app.rag.indexer import RagIndex


@dataclass
class RetrievedChunk:
    path: str
    start_line: int
    end_line: int
    content: str
    score: float


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _embed_query(client: OpenAI, model: str, query: str) -> list[float]:
    response = client.embeddings.create(model=model, input=[query])
    return response.data[0].embedding


async def retrieve_context(
    *,
    query: str,
    db_path: str | Path,
    embed_model: str,
    rerank_model: str | None,
    client: OpenAI | None,
    top_k: int = 5,
    prefilter_k: int = 12,
    enable_rerank: bool = True,
) -> list[RetrievedChunk]:
    if client is None:
        return []
    rag_index = RagIndex(Path(db_path))
    chunks = rag_index.list_chunks()
    if not chunks:
        return []

    query_embedding = _embed_query(client, embed_model, query)

    scored: List[RetrievedChunk] = []
    for chunk in chunks:
        embedding = json.loads(chunk["embedding"])
        score = _cosine_similarity(query_embedding, embedding)
        scored.append(
            RetrievedChunk(
                path=chunk["path"],
                start_line=chunk["start_line"],
                end_line=chunk["end_line"],
                content=chunk["content"],
                score=score,
            )
        )

    scored.sort(key=lambda item: item.score, reverse=True)
    prefiltered = scored[:prefilter_k]

    if enable_rerank and rerank_model and prefiltered:
        indices = await rerank_chunks(query, [chunk.__dict__ for chunk in prefiltered], rerank_model)
        if indices:
            reranked = [prefiltered[i] for i in indices if i < len(prefiltered)]
            return reranked[:top_k]

    return prefiltered[:top_k]


def format_retrieved_chunks(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return ""
    blocks = []
    for chunk in chunks:
        snippet = chunk.content.strip()
        if len(snippet) > 1200:
            snippet = snippet[:1200] + "..."
        blocks.append(
            "\n".join(
                [
                    f"File: {chunk.path}",
                    f"Lines: {chunk.start_line}-{chunk.end_line}",
                    "Content:",
                    snippet,
                ]
            )
        )
    return "\n\n---\n\n".join(blocks)
```

# FILE: app/services/__init__.py
```
from app.services import math_sandbox
```

# FILE: app/services/library.py
```
from __future__ import annotations

import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from app.services.parsing.pdf_parser import PdfTextError, extract_pdf_text


@dataclass
class LibraryResource:
    id: int
    title: str
    file_name: str
    file_type: str
    raw_path: str
    text_path: str
    uploaded_at: str


class LibraryStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS library_resources (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    raw_path TEXT NOT NULL,
                    text_path TEXT NOT NULL,
                    uploaded_at TEXT NOT NULL
                )
                """
            )

    def add_resource(
        self,
        *,
        title: str,
        file_name: str,
        file_type: str,
        raw_path: Path,
        text_path: Path,
    ) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO library_resources (title, file_name, file_type, raw_path, text_path, uploaded_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    file_name,
                    file_type,
                    str(raw_path),
                    str(text_path),
                    datetime.utcnow().isoformat(),
                ),
            )
            return int(cursor.lastrowid)

    def list_resources(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, file_name, file_type, raw_path, text_path, uploaded_at
                FROM library_resources
                ORDER BY uploaded_at DESC
                """
            ).fetchall()
            return [dict(row) for row in rows]

    def get_resource(self, resource_id: int) -> dict | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, title, file_name, file_type, raw_path, text_path, uploaded_at
                FROM library_resources
                WHERE id = ?
                """,
                (resource_id,),
            ).fetchone()
            return dict(row) if row else None

    def delete_resource(self, resource_id: int) -> dict | None:
        resource = self.get_resource(resource_id)
        if resource is None:
            return None
        with self._connect() as conn:
            conn.execute("DELETE FROM library_resources WHERE id = ?", (resource_id,))
        return resource


def _safe_suffix(name: str) -> str:
    lowered = name.lower()
    if lowered.endswith(".pdf"):
        return ".pdf"
    if lowered.endswith(".txt"):
        return ".txt"
    if lowered.endswith(".md"):
        return ".md"
    return ""


def ingest_resource(
    *,
    store: LibraryStore,
    raw_dir: Path,
    text_dir: Path,
    file_name: str,
    file_bytes: bytes,
    title: str | None = None,
) -> dict:
    suffix = _safe_suffix(file_name)
    if not suffix:
        raise ValueError("Only PDF, TXT, and MD files are supported.")

    raw_dir.mkdir(parents=True, exist_ok=True)
    text_dir.mkdir(parents=True, exist_ok=True)

    stem = Path(file_name).stem
    token = uuid.uuid4().hex
    safe_title = title.strip() if title and title.strip() else stem

    raw_path = raw_dir / f"{token}_{stem}{suffix}"
    raw_path.write_bytes(file_bytes)

    text_content = ""
    if suffix == ".pdf":
        try:
            text_content = extract_pdf_text(raw_path)
        except PdfTextError as exc:
            raw_path.unlink(missing_ok=True)
            raise ValueError(str(exc)) from exc
    else:
        text_content = file_bytes.decode("utf-8", errors="ignore")

    if not text_content.strip():
        raw_path.unlink(missing_ok=True)
        raise ValueError("Uploaded file produced empty text.")

    text_path = text_dir / f"{token}_{stem}.txt"
    text_path.write_text(text_content, encoding="utf-8")

    resource_id = store.add_resource(
        title=safe_title,
        file_name=file_name,
        file_type=suffix.replace(".", ""),
        raw_path=raw_path,
        text_path=text_path,
    )

    return {
        "resource_id": resource_id,
        "title": safe_title,
        "raw_path": str(raw_path),
        "text_path": str(text_path),
    }
```

# FILE: app/services/math_sandbox.py
```
from __future__ import annotations

import re
from typing import Iterable

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)


_TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)

_ALLOWED_FUNCS = {
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "sqrt": sp.sqrt,
    "log": sp.log,
    "ln": sp.log,
    "exp": sp.exp,
    "abs": sp.Abs,
}

_ALLOWED_CONSTS = {
    "pi": sp.pi,
    "e": sp.E,
    "E": sp.E,
}

_MAX_LEN = 500


class SandboxError(ValueError):
    pass


def _extract_symbol_names(expression: str) -> Iterable[str]:
    tokens = set(re.findall(r"[A-Za-z]+", expression))
    for token in tokens:
        if token in _ALLOWED_FUNCS or token in _ALLOWED_CONSTS:
            continue
        if token.isupper() and len(token) > 1:
            continue
        yield token


def _build_locals(expression: str, extra_symbols: Iterable[str] | None = None) -> dict:
    local_dict: dict[str, object] = {}
    local_dict.update(_ALLOWED_FUNCS)
    local_dict.update(_ALLOWED_CONSTS)
    for name in _extract_symbol_names(expression):
        local_dict[name] = sp.symbols(name)
    if extra_symbols:
        for name in extra_symbols:
            local_dict[name] = sp.symbols(name)
    return local_dict


def parse_expression(expression: str) -> sp.Expr:
    if not expression or not expression.strip():
        raise SandboxError("Expression is empty.")
    if len(expression) > _MAX_LEN:
        raise SandboxError("Expression too long for sandbox.")
    local_dict = _build_locals(expression)
    return parse_expr(expression, local_dict=local_dict, transformations=_TRANSFORMS, evaluate=True)


def parse_equation(equation: str) -> sp.Eq:
    if not equation or not equation.strip():
        raise SandboxError("Equation is empty.")
    if "=" in equation:
        left, right = equation.split("=", 1)
        return sp.Eq(parse_expression(left), parse_expression(right))
    return sp.Eq(parse_expression(equation), 0)


def calculate(expression: str) -> str:
    expr = parse_expression(expression)
    simplified = sp.simplify(expr)
    if not simplified.free_symbols:
        return str(sp.N(simplified))
    return str(simplified)


def simplify_expression(expression: str) -> str:
    expr = parse_expression(expression)
    return str(sp.simplify(expr))


def solve_equation(equation: str, variable: str = "x") -> list[str]:
    var = sp.symbols(variable)
    eq = parse_equation(equation)
    solutions = sp.solve(eq, var)
    if isinstance(solutions, dict):
        return [f"{key} = {value}" for key, value in solutions.items()]
    return [str(sol) for sol in solutions]


def differentiate_expression(expression: str, variable: str = "x") -> str:
    var = sp.symbols(variable)
    expr = parse_expression(expression)
    return str(sp.diff(expr, var))


def integrate_expression(expression: str, variable: str = "x") -> str:
    var = sp.symbols(variable)
    expr = parse_expression(expression)
    return str(sp.integrate(expr, var))


def factor_expression(expression: str) -> str:
    expr = parse_expression(expression)
    return str(sp.factor(expr))


def expand_expression(expression: str) -> str:
    expr = parse_expression(expression)
    return str(sp.expand(expr))
```

# FILE: app/services/parsing/__init__.py
```
```

# FILE: app/services/parsing/pdf_parser.py
```
from __future__ import annotations

import subprocess
from pathlib import Path


class PdfTextError(RuntimeError):
    pass


def extract_pdf_text(path: Path) -> str:
    if not path.exists():
        raise PdfTextError(f"PDF not found: {path}")
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", str(path), "-"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise PdfTextError("pdftotext is not installed. Install poppler-utils.") from exc
    except subprocess.CalledProcessError as exc:
        raise PdfTextError(f"pdftotext failed: {exc.stderr}") from exc
    if not result.stdout.strip():
        raise PdfTextError("pdftotext produced empty output.")
    return result.stdout
```

# FILE: app/static/app.css
```
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=IBM+Plex+Mono:wght@400;600&display=swap');

:root {
  --bg: #0f1115;
  --panel: #161a22;
  --panel-light: #1e2430;
  --accent: #f2b35b;
  --accent-2: #4fd1c5;
  --text: #f5f5f5;
  --muted: #a8b0bf;
  --danger: #ff6b6b;
  --shadow: 0 20px 40px rgba(0, 0, 0, 0.35);
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: "Space Grotesk", "Helvetica Neue", sans-serif;
  background: radial-gradient(circle at top, #1c2230 0%, #0f1115 55%);
  color: var(--text);
  min-height: 100vh;
  position: relative;
}

.bg-orbit {
  position: fixed;
  width: 520px;
  height: 520px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(79, 209, 197, 0.15), transparent 70%);
  top: -120px;
  right: -140px;
  filter: blur(10px);
  z-index: 0;
}

.bg-grid {
  position: fixed;
  inset: 0;
  background-image: linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px);
  background-size: 60px 60px;
  pointer-events: none;
  z-index: 0;
}

.app-shell {
  position: relative;
  z-index: 1;
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px 24px 48px;
  animation: fade-in 0.6s ease;
}

@keyframes fade-in {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 24px;
}

.brand {
  display: flex;
  gap: 16px;
  align-items: center;
}

.brand-mark {
  width: 48px;
  height: 48px;
  border-radius: 14px;
  background: linear-gradient(135deg, var(--accent-2), #5ad0ff);
  display: grid;
  place-items: center;
  font-weight: 700;
  color: #0f1115;
}

.subtitle {
  color: var(--muted);
  margin: 4px 0 0;
}

.status-pill {
  padding: 10px 16px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
  font-size: 0.9rem;
  color: var(--accent);
  box-shadow: var(--shadow);
}

.app-body {
  display: grid;
  grid-template-columns: 1fr 1.4fr;
  gap: 24px;
}

.panel,
.chat-panel {
  background: var(--panel);
  border-radius: 20px;
  padding: 20px;
  box-shadow: var(--shadow);
}

.panel h2,
.chat-panel h2 {
  margin-top: 0;
}

.stack {
  display: grid;
  gap: 12px;
}

label {
  display: grid;
  gap: 6px;
  font-size: 0.9rem;
  color: var(--muted);
}

input,
select,
textarea {
  background: var(--panel-light);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 10px;
  padding: 10px 12px;
  color: var(--text);
  font-size: 0.95rem;
}

textarea {
  resize: vertical;
  min-height: 60px;
  font-family: "IBM Plex Mono", monospace;
}

button {
  background: linear-gradient(135deg, var(--accent), #f29c38);
  border: none;
  padding: 12px 16px;
  color: #1a1a1a;
  border-radius: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s ease;
}

button:hover {
  transform: translateY(-2px);
}

.panel-block {
  margin-top: 12px;
  background: rgba(255, 255, 255, 0.04);
  padding: 12px;
  border-radius: 12px;
  font-size: 0.9rem;
  color: var(--muted);
}

.toggle-row {
  display: grid;
  gap: 8px;
}

.toggle {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.85rem;
  color: var(--muted);
}

.button-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin: 12px 0;
}

.ghost-btn {
  background: transparent;
  border: 1px solid rgba(242, 179, 91, 0.5);
  color: var(--accent);
  padding: 8px 12px;
  border-radius: 10px;
  font-size: 0.8rem;
}

.ghost-btn:hover {
  transform: translateY(-1px);
}

.resource-list {
  display: grid;
  gap: 8px;
  font-size: 0.85rem;
  color: var(--muted);
}

.resource-item {
  background: rgba(255, 255, 255, 0.04);
  padding: 8px 10px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.danger-btn {
  background: transparent;
  border: 1px solid rgba(255, 107, 107, 0.6);
  color: var(--danger);
  padding: 6px 10px;
  border-radius: 10px;
  font-size: 0.75rem;
}

.danger-btn:hover {
  transform: translateY(-1px);
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.chip {
  background: rgba(79, 209, 197, 0.18);
  color: var(--accent-2);
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 0.75rem;
}

.chat-log {
  margin: 16px 0;
  display: grid;
  gap: 12px;
  max-height: 480px;
  overflow-y: auto;
  padding-right: 6px;
}

.chat-bubble {
  padding: 12px 14px;
  border-radius: 14px;
  max-width: 80%;
  line-height: 1.4;
  font-size: 0.95rem;
  white-space: pre-wrap;
}

.chat-bubble.user {
  justify-self: end;
  background: rgba(242, 179, 91, 0.16);
  border: 1px solid rgba(242, 179, 91, 0.4);
}

.chat-bubble.assistant {
  justify-self: start;
  background: rgba(79, 209, 197, 0.12);
  border: 1px solid rgba(79, 209, 197, 0.25);
}

.chat-input {
  display: grid;
  gap: 10px;
}

@media (max-width: 980px) {
  .app-body {
    grid-template-columns: 1fr;
  }
  .chat-log {
    max-height: 360px;
  }
}
```

