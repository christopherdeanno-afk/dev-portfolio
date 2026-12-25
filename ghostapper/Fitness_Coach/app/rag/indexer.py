from __future__ import annotations

import json
import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


# Include all text-based source code and documentation
INCLUDE_EXTS = {".py", ".md", ".html", ".css", ".js", ".txt", ".json", ".yaml", ".yml"}

# Exclude directories that shouldn't be indexed
EXCLUDE_DIRS = {
    ".git", 
    ".venv", 
    "__pycache__", 
    "data", 
    "node_modules", 
    ".pytest_cache",
    "meta",  # Exclude scientific_papers/meta/ - only index txt/
}

TARGET_CHARS = 1200
OVERLAP_CHARS = 200
MAX_CHUNK_CHARS = 20000  # Hard limit: 8192 tokens ≈ 32k chars, use 20k for safety (1 token ≈ 4 chars)
EMBED_BATCH_SIZE = 64
MAX_FILE_BYTES = 2_500_000


@dataclass
class ChunkRecord:
    path: str
    chunk_index: int
    start_line: int
    end_line: int
    content: str


def _iter_source_files(root: Path) -> Iterable[Path]:
    """
    Iterate all indexable files in the project.
    Indexes EVERYTHING except excluded directories - this includes:
    - All Python source code (app/)
    - All documentation (.md files)
    - All web files (.html, .css, .js)
    - All research files
    - All configuration files
    
    This gives the agent "self-awareness" - it can search and cite its own code.
    """
    def is_excluded(part: str) -> bool:
        return (
            part in EXCLUDE_DIRS
            or part.startswith(".temp_audit")
            or part.startswith("temp_audit")
        )

    for path in root.rglob("*"):
        # Skip symlinks
        if path.is_symlink():
            continue
        
        # Skip excluded directories
        if path.is_dir() and is_excluded(path.name):
            continue
        
        # Only process files
        if not path.is_file():
            continue
        
        # Check if any parent directory is excluded
        if any(is_excluded(part) for part in path.parts):
            continue
        
        # Check file extension
        if path.suffix.lower() not in INCLUDE_EXTS:
            continue
        
        # Check file size
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
        except OSError:
            continue

        # Skip files explicitly marked as archived historical snapshots.
        if path.suffix.lower() in {".md", ".txt"} and _is_archived_doc(path):
            continue
        
        yield path


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n").replace("\r", "\n")


def _is_archived_doc(path: Path) -> bool:
    """
    Detect docs intentionally marked as historical/outdated.

    We keep these files for humans, but excluding them from indexing avoids
    retrieval contamination from stale implementation notes.
    """
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            first_line = handle.readline(256).strip()
    except OSError:
        return False
    return first_line.startswith("ARCHIVE NOTE (")


def _split_oversized_chunk(chunk_text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split a chunk that's too large into smaller pieces."""
    if len(chunk_text) <= max_chars:
        return [chunk_text]
    
    # Split into smaller pieces
    pieces = []
    lines = chunk_text.split("\n")
    current = []
    current_len = 0
    
    for line in lines:
        line_len = len(line) + 1
        if current_len + line_len > max_chars and current:
            pieces.append("\n".join(current))
            current = [line]
            current_len = line_len
        else:
            current.append(line)
            current_len += line_len
    
    if current:
        pieces.append("\n".join(current))
    
    return pieces


def _chunk_text_with_lines(
    text: str,
    target_chars: int = TARGET_CHARS,
    overlap_chars: int = OVERLAP_CHARS,
) -> list[tuple[int, int, str]]:
    lines = text.split("\n")
    if not lines:
        return []

    chunks: list[tuple[int, int, str]] = []
    start = 0
    total_lines = len(lines)

    while start < total_lines:
        end = start
        current_chars = 0

        while end < total_lines:
            line_len = len(lines[end]) + 1
            if end > start and current_chars + line_len > target_chars:
                break
            current_chars += line_len
            end += 1

        chunk_text = "\n".join(lines[start:end]).strip()
        if chunk_text:
            chunks.append((start + 1, end, chunk_text))

        if end >= total_lines:
            break

        # Slide back by overlap_chars to preserve context continuity.
        next_start = end
        overlap = 0
        while next_start > start and overlap < overlap_chars:
            next_start -= 1
            overlap += len(lines[next_start]) + 1

        if next_start <= start:
            start = end
        else:
            start = next_start

    return chunks


def _create_client(api_key: str):
    try:
        from openai import OpenAI
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("The `openai` package is required for embeddings. Install requirements first.") from exc

    return OpenAI(api_key=api_key)


def _embed_texts(client, texts: Iterable[str], model: str) -> list[list[float]]:
    text_list = list(texts)
    if not text_list:
        return []
    
    # Validate all texts are within size limit
    for i, text in enumerate(text_list):
        if len(text) > MAX_CHUNK_CHARS:
            raise RuntimeError(
                f"Chunk {i} is too large: {len(text)} chars (max: {MAX_CHUNK_CHARS}). "
                f"This should have been split! Preview: {text[:200]}..."
            )
    
    response = client.embeddings.create(model=model, input=text_list)
    return [item.embedding for item in response.data]


def _init_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            start_line INTEGER NOT NULL,
            end_line INTEGER NOT NULL,
            content TEXT NOT NULL,
            embedding TEXT NOT NULL
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_chunks_path ON chunks(path)")
    # Full-text index enables lexical retrieval (BM25) to complement
    # semantic embeddings. We keep it in the same SQLite DB for simplicity.
    conn.execute(
        """
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts
        USING fts5(content, path, tokenize='porter unicode61')
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    conn.commit()


def _refresh_fts_index(conn: sqlite3.Connection) -> None:
    """Rebuild lexical index from the canonical chunks table."""
    conn.execute("DELETE FROM chunks_fts")
    conn.execute(
        """
        INSERT INTO chunks_fts(rowid, content, path)
        SELECT id, content, path FROM chunks
        """
    )
    conn.commit()


def _upsert_metadata(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        """
        INSERT INTO metadata(key, value) VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value=excluded.value
        """,
        (key, value),
    )


def build_index(root: Path, db_path: Path, embed_model: str) -> int:
    """
    Build the RAG index and return number of indexed chunks.
    
    This indexes:
    - All Python source code (gives agent self-awareness)
    - All documentation files
    - All research papers
    - All web interface files
    
    The agent can then search and cite its own code to explain what it can do!
    """
    root = Path(root).resolve()
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is required to build the embedding index.")

    print("🔍 Scanning for indexable files...")
    files = list(_iter_source_files(root))
    print(f"📁 Found {len(files)} files to index")
    
    chunk_records: list[ChunkRecord] = []
    file_count = 0

    for file_path in files:
        text = _read_text(file_path)
        if not text.strip():
            continue
        
        rel_path = str(file_path.relative_to(root))
        chunks = _chunk_text_with_lines(text)
        
        chunk_counter = 0
        for idx, (start_line, end_line, chunk_text) in enumerate(chunks):
            # Split oversized chunks to prevent token limit errors (8192 token limit)
            split_pieces = _split_oversized_chunk(chunk_text)
            
            # Log if we had to split
            if len(split_pieces) > 1:
                print(f"   ⚠️  Split large chunk in {rel_path} into {len(split_pieces)} pieces (was {len(chunk_text)} chars)")
            
            for piece in split_pieces:
                chunk_records.append(
                    ChunkRecord(
                        path=rel_path,
                        chunk_index=chunk_counter,
                        start_line=start_line,
                        end_line=end_line,
                        content=piece,
                    )
                )
                chunk_counter += 1
        
        file_count += 1
        if file_count % 10 == 0:
            print(f"   Processed {file_count}/{len(files)} files...")

    if not chunk_records:
        raise RuntimeError("No indexable text files were found.")

    print(f"\n🧠 Creating embeddings for {len(chunk_records)} chunks...")
    print(f"   Using model: {embed_model}")
    
    client = _create_client(api_key)
    conn = sqlite3.connect(db_path)
    try:
        _init_schema(conn)
        conn.execute("DELETE FROM chunks")
        conn.execute("DELETE FROM chunks_fts")
        
        total_batches = (len(chunk_records) + EMBED_BATCH_SIZE - 1) // EMBED_BATCH_SIZE

        for batch_num, i in enumerate(range(0, len(chunk_records), EMBED_BATCH_SIZE), 1):
            batch = chunk_records[i : i + EMBED_BATCH_SIZE]
            vectors = _embed_texts(client, [record.content for record in batch], embed_model)
            if len(vectors) != len(batch):
                raise RuntimeError("Embedding API returned an unexpected vector count.")

            conn.executemany(
                """
                INSERT INTO chunks(path, chunk_index, start_line, end_line, content, embedding)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        record.path,
                        record.chunk_index,
                        record.start_line,
                        record.end_line,
                        record.content,
                        json.dumps(vector),
                    )
                    for record, vector in zip(batch, vectors, strict=True)
                ],
            )
            conn.commit()
            print(f"   Batch {batch_num}/{total_batches} complete ({len(batch)} chunks)")

        # Build lexical search index after all chunk inserts finish.
        _refresh_fts_index(conn)

        _upsert_metadata(conn, "embedding_model", embed_model)
        _upsert_metadata(conn, "indexed_at", datetime.now(timezone.utc).isoformat())
        _upsert_metadata(conn, "chunk_count", str(len(chunk_records)))
        _upsert_metadata(conn, "lexical_index", "fts5_bm25")
        conn.commit()
        
        print(f"\n✅ Index built successfully!")
        print(f"   Total chunks: {len(chunk_records)}")
        print(f"   Total files: {file_count}")
        print(f"   Database: {db_path}")
    finally:
        conn.close()

    return len(chunk_records)
