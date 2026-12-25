#!/usr/bin/env python3
"""Build page-numbered manuscript chunk folders.

This script is intentionally local to the manuscript workbench. It reads the
organized source/derivative folders, creates a working manuscript master, then
splits that text into page files grouped as 25-page chunk folders.
"""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHAIN = ROOT / "01_project_control" / "02_page_numbered_working_manuscript"
PAGES_ROOT = CHAIN / "pages"
EXPORTS_ROOT = CHAIN / "compiled_exports"

SOURCE_CHAIN = (
    CHAIN
    / "03_current_synthesis_and_navigation"
    / "04_rebuilt_master_derivative_work"
    / "05_strict_derivation_derivative_work"
    / "06_proofs_rebuttals_and_status_maps"
    / "07_qcd_cosmology_closure_derivative_work"
    / "08_complete_v3_law_source_trunk"
)

TARGET_WORDS_PER_PAGE = 500
PAGES_PER_CHUNK = 25


@dataclass(frozen=True)
class SourceDoc:
    title: str
    path: Path


def source_docs() -> list[SourceDoc]:
    synthesis = CHAIN / "03_current_synthesis_and_navigation" / "current_synthesis_files"
    rebuilt = CHAIN / "03_current_synthesis_and_navigation" / "04_rebuilt_master_derivative_work" / "rebuilt_master_files"
    strict = rebuilt.parent / "05_strict_derivation_derivative_work" / "strict_derivation_files"
    proofs = strict.parent / "06_proofs_rebuttals_and_status_maps" / "proof_rebuttal_status_files"
    closure = proofs.parent / "07_qcd_cosmology_closure_derivative_work" / "qcd_horizon_closure_files"
    v3 = closure.parent / "08_complete_v3_law_source_trunk" / "v3_source_trunk_files"

    ordered = [
        SourceDoc("Current Unified Master", synthesis / "CAUSAL_COHERENCE_UNIFIED_MASTER.md"),
        SourceDoc("New Theory Parts", synthesis / "new_theory_parts.md"),
        SourceDoc("Rebuilt Master", rebuilt / "CAUSAL_COHERENCE_REBUILT_MASTER_2026-06-13.md"),
        SourceDoc("First Principle Rebuild", strict / "CAUSAL_COHERENCE_FROM_FIRST_PRINCIPLE.md"),
        SourceDoc("Strict Derivation Ledger", strict / "CAUSAL_COHERENCE_STRICT_DERIVATION_LEDGER.md"),
        SourceDoc("Strict Steps 1 To 13", strict / "CAUSAL_COHERENCE_STRICT_STEPS_1_TO_13.md"),
        SourceDoc("Hard Gaps Spin2 Horizon", strict / "CAUSAL_COHERENCE_HARD_GAPS_SPIN2_HORIZON.md"),
        SourceDoc("Claim Status Map", proofs / "CLAIM_STATUS_MAP.md"),
        SourceDoc("Corrected Verdict Rebuttal", proofs / "REBUTTAL_TO_CORRECTED_VERDICT.md"),
        SourceDoc("Response To Hard Complaints", proofs / "RESPONSE_TO_HARD_COMPLAINTS.md"),
        SourceDoc("Six Burden Phase Proof", proofs / "CAUSAL_BARYON_SIX_BURDEN_PHASE_PROOF.md"),
        SourceDoc("QCD Alpha Delay Loop Closure", closure / "CAUSAL_QCD_ALPHA_DELAY_LOOP_CLOSURE.md"),
        SourceDoc("QCD Gamma Eff Closure", closure / "CAUSAL_QCD_GAMMA_EFF_FROM_CHANNEL_BUFFER_CLOSURE.md"),
        SourceDoc("QCD M Eff Bridge Closure", closure / "CAUSAL_QCD_M_EFF_FROM_BRIDGE_CONSTANT_CLOSURE.md"),
        SourceDoc("QCD M Eff Retarded Virial", closure / "CAUSAL_QCD_M_EFF_FROM_RETARDED_VIRIAL_ATTACK.md"),
        SourceDoc("QCD Xi Bridge Patch Selector", closure / "CAUSAL_QCD_XI_BRIDGE_PATCH_SELECTOR.md"),
        SourceDoc("H Lambda Six Burden Closure", closure / "CAUSAL_H_LAMBDA_SIX_BURDEN_CLOSURE.md"),
        SourceDoc("Horizon Beta Phase Geometry", closure / "CAUSAL_HORIZON_BETA_PHASE_GEOMETRY_ATTACK.md"),
        SourceDoc("Horizon Evolution First Principle", closure / "CAUSAL_HORIZON_EVOLUTION_FROM_FIRST_PRINCIPLE.md"),
        SourceDoc("Horizon H0 Bidirectional Closure", closure / "CAUSAL_HORIZON_H0_BIDIRECTIONAL_CLOSURE.md"),
        SourceDoc("Horizon H0 Rebuttal Math Fix", closure / "CAUSAL_HORIZON_H0_REBUTTAL_MATH_FIX.md"),
        SourceDoc("Horizon R Lambda Entropy Tension", closure / "CAUSAL_HORIZON_RLAMBDA_ENTROPY_TENSION_ATTACK.md"),
        SourceDoc("Horizon R Lambda Microcoherence", closure / "CAUSAL_HORIZON_RLAMBDA_MICROCOHERENCE_CLOSURE.md"),
        SourceDoc("Complete V3 Law Source Trunk", v3 / "CAUSAL_COHERENCE_COMPLETE_V3.txt"),
    ]
    missing = [doc.path for doc in ordered if not doc.path.exists()]
    if missing:
        raise SystemExit("Missing source docs:\n" + "\n".join(str(path) for path in missing))
    return ordered


def read_source(doc: SourceDoc) -> str:
    text = doc.path.read_text(encoding="utf-8")
    rel = doc.path.relative_to(ROOT)
    return f"# Source: {doc.title}\n\nSource path: `{rel}`\n\n{text.strip()}\n"


def word_count(text: str) -> int:
    return len(re.findall(r"\S+", text))


def split_pages(master_text: str) -> list[str]:
    blocks = [block.strip() for block in re.split(r"\n{2,}", master_text) if block.strip()]
    pages: list[str] = []
    current: list[str] = []
    current_words = 0

    for block in blocks:
        block_words = word_count(block)
        if current and current_words + block_words > TARGET_WORDS_PER_PAGE:
            pages.append("\n\n".join(current).strip())
            current = []
            current_words = 0
        current.append(block)
        current_words += block_words

    if current:
        pages.append("\n\n".join(current).strip())

    return pages


def reset_chunk_folders() -> None:
    PAGES_ROOT.mkdir(parents=True, exist_ok=True)
    for child in PAGES_ROOT.iterdir():
        if child.is_dir() and re.match(r"chunk_\d{3}_pages_\d{3}_\d{3}$", child.name):
            shutil.rmtree(child)


def write_pages(pages: list[str]) -> None:
    reset_chunk_folders()
    index_lines = [
        "# Manuscript Page Index",
        "",
        f"- Target words per page: `{TARGET_WORDS_PER_PAGE}`",
        f"- Pages per chunk folder: `{PAGES_PER_CHUNK}`",
        f"- Total pages: `{len(pages)}`",
        "",
        "## Chunks",
        "",
    ]

    for idx, body in enumerate(pages, start=1):
        chunk_number = ((idx - 1) // PAGES_PER_CHUNK) + 1
        chunk_start = ((chunk_number - 1) * PAGES_PER_CHUNK) + 1
        chunk_end = min(chunk_start + PAGES_PER_CHUNK - 1, len(pages))
        chunk_dir = PAGES_ROOT / f"chunk_{chunk_number:03d}_pages_{chunk_start:03d}_{chunk_end:03d}"
        chunk_dir.mkdir(parents=True, exist_ok=True)
        page_path = chunk_dir / f"PAGE_{idx:03d}.md"
        page_path.write_text(
            f"# Page {idx:03d}\n\n"
            f"Chunk: `{chunk_dir.name}`\n\n"
            f"{body}\n",
            encoding="utf-8",
        )

    chunk_dirs = sorted(p for p in PAGES_ROOT.iterdir() if p.is_dir() and p.name.startswith("chunk_"))
    for chunk_dir in chunk_dirs:
        page_files = sorted(chunk_dir.glob("PAGE_*.md"))
        first = page_files[0].stem.replace("PAGE_", "") if page_files else "000"
        last = page_files[-1].stem.replace("PAGE_", "") if page_files else "000"
        rel = chunk_dir.relative_to(ROOT)
        index_lines.append(f"- `{rel}`: pages `{first}`-`{last}`")

    (PAGES_ROOT / "MANUSCRIPT_PAGE_INDEX.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")


def main() -> int:
    docs = source_docs()
    master_parts = [
        "# Causal Coherence Working Manuscript",
        "",
        "This working manuscript is assembled from the organized derivative source files in this workbench.",
        "The page files are navigation units for AI review and editing, not final print pagination.",
        "",
        "## Source Order",
        "",
    ]
    for doc in docs:
        master_parts.append(f"- `{doc.title}` -> `{doc.path.relative_to(ROOT)}`")
    master_parts.append("")
    master_parts.extend(read_source(doc) for doc in docs)

    master_text = "\n".join(master_parts).strip() + "\n"
    EXPORTS_ROOT.mkdir(parents=True, exist_ok=True)
    (EXPORTS_ROOT / "working_manuscript_master.md").write_text(master_text, encoding="utf-8")

    pages = split_pages(master_text)
    write_pages(pages)
    print(f"Built {len(pages)} pages in {PAGES_ROOT}")
    print(f"Chunk size: {PAGES_PER_CHUNK} pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
