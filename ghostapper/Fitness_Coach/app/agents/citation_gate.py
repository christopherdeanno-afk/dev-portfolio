"""Citation gate enforcement - ensures zero hallucination through mandatory citations."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app.rag.retriever import RetrievedChunk

logger = logging.getLogger(__name__)

# Claim indicators - phrases that signal factual assertions
CLAIM_INDICATORS = [
    " is ", " are ", " was ", " were ", " has ", " have ", " does ", " do ",
    " causes ", " leads to ", " results in ", " triggers ", " drives ",
    " increases ", " decreases ", " reduces ", " improves ", " worsens ",
    " shows ", " demonstrates ", " proves ", " indicates ", " suggests ",
    " percent ", " times ", " fold ", " higher ", " lower ",
]

# Citation patterns - required formats
CITATION_PATTERNS = [
    # Supports nested paths and filenames with spaces/hyphens.
    r'[\w./ -]+\.(txt|md|py|json|html|css|js):\d+-\d+',
    r'Source:',                              # "Source:" header
    r'Evidence:',                            # "Evidence:" header
    r'lines \d+-\d+',                        # "lines 10-20"
]

# Insufficient evidence phrases
INSUFFICIENT_EVIDENCE_PHRASES = [
    "insufficient evidence",
    "don't have sufficient evidence",
    "don't have enough information",
    "cannot answer",
    "cannot confidently",
    "limited information",
    "outside my knowledge base",
    "not in my indexed sources",
]

# Uncertainty acknowledgment phrases
UNCERTAINTY_PHRASES = [
    "insufficient evidence",
    "limited information",
    "cannot confidently",
    "not enough detail",
    "unclear from my sources",
]


@dataclass
class CitationGateResult:
    """Result of citation gate validation."""
    passed: bool
    response: str
    violation_reason: Optional[str] = None
    chunks_used: Optional[list[str]] = None
    metadata: Optional[dict] = None


def _normalize_path(value: str) -> str:
    """Normalize citation/chunk paths for resilient matching."""
    return value.replace("\\", "/").lstrip("./").strip()


def _chunk_relevance(chunk: RetrievedChunk) -> float:
    """Prefer semantic similarity when available; fallback to legacy score."""
    semantic = getattr(chunk, "semantic_score", None)
    if isinstance(semantic, (int, float)):
        return float(semantic)
    return float(chunk.score)


def enforce_citation_gate(
    response: str,
    retrieved_chunks: list[RetrievedChunk],
    min_chunks: int = 1,
    min_similarity: float = 0.3,
    strict_mode: bool = True,
) -> CitationGateResult:
    """
    Enforce citation requirements per EVIDENCE_POLICY.md.
    
    Validates agent responses against 5 rules:
    1. Claims require citations
    2. No chunks = state insufficient evidence
    3. Low similarity = acknowledge uncertainty
    4. Citation format validation
    5. Citations must match retrieved chunks
    
    Args:
        response: Agent's generated response text
        retrieved_chunks: Chunks retrieved from knowledge base
        min_chunks: Minimum chunks required for factual claims
        min_similarity: Minimum cosine similarity threshold
        strict_mode: If True, enforce all rules. If False, warn only.
    
    Returns:
        CitationGateResult with pass/fail status and details
    """
    # Validate inputs
    if not isinstance(response, str):
        raise ValueError("Response must be a string")
    if not isinstance(retrieved_chunks, list):
        raise ValueError("Retrieved chunks must be a list")
    
    response_lower = response.lower()
    
    # Rule 1: Claims require citations
    has_claims = any(indicator in response_lower for indicator in CLAIM_INDICATORS)
    has_citations = any(re.search(pattern, response) for pattern in CITATION_PATTERNS)
    
    if has_claims and not has_citations:
        logger.warning("Rule 1 violation: Claims without citations")
        return CitationGateResult(
            passed=False,
            response="",
            violation_reason="RULE_1_VIOLATION: Response contains factual claims "
                            "without citations. Every claim must cite source file "
                            "and line numbers per EVIDENCE_POLICY.md.",
            metadata={"rule": 1, "has_claims": True, "has_citations": False}
        )
    
    # Rule 2: No chunks = state insufficient evidence
    if len(retrieved_chunks) == 0:
        states_insufficient = any(
            phrase in response_lower 
            for phrase in INSUFFICIENT_EVIDENCE_PHRASES
        )
        if not states_insufficient:
            logger.warning("Rule 2 violation: No chunks, no insufficient evidence statement")
            return CitationGateResult(
                passed=False,
                response="",
                violation_reason="RULE_2_VIOLATION: No chunks retrieved but agent "
                                "didn't state insufficient evidence. Agent must "
                                "explicitly acknowledge knowledge gaps.",
                metadata={"rule": 2, "chunks_count": 0}
            )
    
    # Rule 3: Low similarity = acknowledge uncertainty
    if retrieved_chunks:
        max_similarity = max(_chunk_relevance(chunk) for chunk in retrieved_chunks)
        if max_similarity < min_similarity:
            acknowledges_uncertainty = any(
                phrase in response_lower 
                for phrase in UNCERTAINTY_PHRASES
            )
            if not acknowledges_uncertainty:
                logger.warning(f"Rule 3 violation: Low similarity ({max_similarity:.2f}), no uncertainty")
                return CitationGateResult(
                    passed=False,
                    response="",
                    violation_reason=f"RULE_3_VIOLATION: Low chunk relevance "
                                    f"(max {max_similarity:.2f}) without uncertainty acknowledgment.",
                    metadata={"rule": 3, "max_similarity": max_similarity}
                )
    
    # Rule 4: Citation format validation
    citation_pattern = r'([\w./ -]+\.(?:txt|md|py|json|html|css|js)):(\d+)-(\d+)'
    citations = re.findall(citation_pattern, response)
    
    if has_claims and len(citations) == 0:
        logger.warning("Rule 4 violation: Claims but no properly formatted citations")
        return CitationGateResult(
            passed=False,
            response="",
            violation_reason="RULE_4_VIOLATION: Claims present but no citations "
                            "in required format (filename.ext:start-end).",
            metadata={"rule": 4, "has_claims": True, "citations_found": 0}
        )
    
    # Rule 5: Citations must match retrieved chunks
    if citations and retrieved_chunks:
        chunk_sources = set()
        for chunk in retrieved_chunks:
            path = _normalize_path(chunk.path)
            chunk_sources.add((path, chunk.start_line, chunk.end_line))
        
        invalid_citations = []
        tolerance = 5  # Allow ±5 line number variance
        
        for citation in citations:
            filename, start, end = citation
            citation_path = _normalize_path(filename)
            citation_name = Path(citation_path).name
            start, end = int(start), int(end)
            
            matched = False
            for chunk_path, chunk_start, chunk_end in chunk_sources:
                chunk_name = Path(chunk_path).name
                same_source = (
                    citation_path == chunk_path
                    or citation_path in chunk_path
                    or chunk_path.endswith(citation_path)
                    or citation_name == chunk_name
                )
                if not same_source:
                    continue

                # Accept exact chunk-boundary cites (legacy behavior).
                boundary_match = (
                    abs(start - chunk_start) <= tolerance
                    and abs(end - chunk_end) <= tolerance
                )
                # Accept subranges that fall inside the retrieved chunk.
                in_chunk_range = (
                    start >= (chunk_start - tolerance)
                    and end <= (chunk_end + tolerance)
                )
                # Accept overlapping cites that still materially overlap.
                overlap_match = not (end < chunk_start - tolerance or start > chunk_end + tolerance)

                if boundary_match or in_chunk_range or overlap_match:
                    matched = True
                    break
            
            if not matched:
                invalid_citations.append(f"{filename}:{start}-{end}")
        
        if invalid_citations:
            logger.warning(f"Rule 5 violation: Invalid citations {invalid_citations}")
            return CitationGateResult(
                passed=False,
                response="",
                violation_reason=f"RULE_5_VIOLATION: Cited sources not in retrieved "
                                f"chunks (possible hallucination): {invalid_citations}",
                metadata={"rule": 5, "invalid_citations": invalid_citations}
            )
    
    # All rules passed
    chunks_used = [
        f"{chunk.path}:{chunk.start_line}-{chunk.end_line}" 
        for chunk in retrieved_chunks
    ]
    
    logger.info(f"Citation gate passed. {len(citations)} citations, {len(chunks_used)} chunks used")
    
    return CitationGateResult(
        passed=True,
        response=response,
        chunks_used=chunks_used,
        metadata={
            "citations_count": len(citations),
            "chunks_count": len(retrieved_chunks),
            "max_similarity": max(_chunk_relevance(chunk) for chunk in retrieved_chunks) if retrieved_chunks else 0.0,
        }
    )
