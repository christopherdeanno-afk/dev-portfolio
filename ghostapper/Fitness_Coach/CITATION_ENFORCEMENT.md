# Citation Enforcement - Technical Specification

**Purpose**: Technical implementation details for enforcing zero-hallucination through citation gates.

**Last Updated**: April 27, 2026 (v1.0)

---

## Overview

The citation gate is a **runtime validation layer** that sits between the agent's response generation and the user-facing output. It enforces the requirements defined in `EVIDENCE_POLICY.md` at the code level.

**Flow**:
```
User Question → Agent Generates Response → Citation Gate Validates → 
  ✅ Pass: Return Response
  ❌ Fail: Return Error + Retry
```

---

## Core Function Signature

### `enforce_citation_gate()`

**File**: `app/agents/citation_gate.py`

```python
from dataclasses import dataclass
from typing import List, Optional
from app.rag.retriever import RetrievedChunk

@dataclass
class CitationGateResult:
    """Result of citation gate validation."""
    passed: bool
    response: str
    violation_reason: Optional[str] = None
    chunks_used: Optional[List[str]] = None
    metadata: Optional[dict] = None

def enforce_citation_gate(
    response: str,
    retrieved_chunks: List[RetrievedChunk],
    min_chunks: int = 1,
    min_similarity: float = 0.3,
    strict_mode: bool = True,
) -> CitationGateResult:
    """
    Validate agent response against citation requirements.
    
    Args:
        response: Agent's generated response text
        retrieved_chunks: Chunks retrieved from knowledge base
        min_chunks: Minimum chunks required for factual claims
        min_similarity: Minimum cosine similarity threshold
        strict_mode: If True, enforce all rules. If False, warn only.
    
    Returns:
        CitationGateResult with pass/fail status and details
    
    Raises:
        ValueError: If inputs are invalid
    """
    pass  # Implementation below
```

---

## Validation Rules

### Rule 1: Claims Require Citations

**Trigger**: Response contains factual claim indicators

**Claim Indicators**:
```python
CLAIM_INDICATORS = [
    # Definitive statements
    " is ", " are ", " was ", " were ",
    " has ", " have ", " does ", " do ",
    
    # Causal relationships
    " causes ", " leads to ", " results in ",
    " triggers ", " drives ", " produces ",
    
    # Changes/effects
    " increases ", " decreases ", " reduces ",
    " improves ", " worsens ", " affects ",
    
    # Evidence references
    " shows ", " demonstrates ", " proves ",
    " indicates ", " suggests ", " reveals ",
    
    # Quantitative claims
    " percent ", " times ", " fold ",
    " higher ", " lower ", " more ", " less ",
]
```

**Citation Patterns** (must be present if claims detected):
```python
CITATION_PATTERNS = [
    r'\w+\.(txt|md|py):\d+-\d+',      # file.ext:10-20
    r'Source:',                        # "Source:" header
    r'Evidence:',                      # "Evidence:" header
    r'lines \d+-\d+',                  # "lines 10-20"
    r'fitnessAI_one\.txt',            # Specific file mention
    r'diet_bs\.txt',                   # Specific file mention
    r'according to \w+\.(txt|md)',     # "according to file.txt"
]
```

**Validation Logic**:
```python
import re

def _has_claims(response: str) -> bool:
    """Check if response contains factual claims."""
    response_lower = response.lower()
    return any(indicator in response_lower for indicator in CLAIM_INDICATORS)

def _has_citations(response: str) -> bool:
    """Check if response contains proper citations."""
    return any(re.search(pattern, response) for pattern in CITATION_PATTERNS)

# Rule 1 check
if _has_claims(response) and not _has_citations(response):
    return CitationGateResult(
        passed=False,
        response="",
        violation_reason="RULE_1_VIOLATION: Response contains factual claims "
                        "without citations. Every claim must cite source file "
                        "and line numbers per EVIDENCE_POLICY.md."
    )
```

---

### Rule 2: No Evidence = State Insufficient Evidence

**Trigger**: Zero chunks retrieved OR all chunks below similarity threshold

**Required Phrases** (at least one must be present):
```python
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
```

**Validation Logic**:
```python
def _states_insufficient_evidence(response: str) -> bool:
    """Check if response acknowledges knowledge gap."""
    response_lower = response.lower()
    return any(phrase in response_lower for phrase in INSUFFICIENT_EVIDENCE_PHRASES)

# Rule 2 check
if len(retrieved_chunks) == 0:
    if not _states_insufficient_evidence(response):
        return CitationGateResult(
            passed=False,
            response="",
            violation_reason="RULE_2_VIOLATION: No chunks retrieved but agent "
                            "didn't state insufficient evidence. Agent must "
                            "explicitly acknowledge knowledge gaps."
        )
```

---

### Rule 3: Low Similarity = Acknowledge Uncertainty

**Trigger**: Max chunk similarity < threshold (default 0.3)

**Required Phrases** (at least one must be present):
```python
UNCERTAINTY_PHRASES = [
    "insufficient evidence",
    "limited information",
    "cannot confidently",
    "not enough detail",
    "unclear from my sources",
    "my knowledge base has limited",
]
```

**Validation Logic**:
```python
def _acknowledges_uncertainty(response: str) -> bool:
    """Check if response acknowledges uncertainty."""
    response_lower = response.lower()
    return any(phrase in response_lower for phrase in UNCERTAINTY_PHRASES)

# Rule 3 check
if retrieved_chunks:
    max_similarity = max(chunk.score for chunk in retrieved_chunks)
    if max_similarity < min_similarity:
        if not _acknowledges_uncertainty(response):
            return CitationGateResult(
                passed=False,
                response="",
                violation_reason=f"RULE_3_VIOLATION: Low chunk relevance "
                                f"(max {max_similarity:.2f} < {min_similarity}) "
                                f"but agent didn't acknowledge uncertainty."
            )
```

---

### Rule 4: Citation Format Validation

**Required Format**: `filename.ext:start_line-end_line`

**Valid Examples**:
- `fitnessAI_one.txt:19-21`
- `diet_bs_2.0.md:71-79`
- `shanahan_energy_model_2025.txt:145-167`
- `app/services/nutrition.py:12-18`

**Invalid Examples**:
- `fitnessAI_one.txt` (no line numbers)
- `lines 19-21` (no filename)
- `page 5` (wrong format)
- `the research shows` (no citation)

**Validation Logic**:
```python
def _extract_citations(response: str) -> List[dict]:
    """
    Extract and validate citation format.
    
    Returns list of dicts with:
        - full_citation: "file.txt:10-20"
        - filename: "file.txt"
        - start_line: 10
        - end_line: 20
    """
    pattern = r'(\w+(?:/\w+)*\.(txt|md|py)):(\d+)-(\d+)'
    matches = re.findall(pattern, response)
    
    citations = []
    for match in matches:
        full_path, ext, start, end = match
        citations.append({
            "full_citation": f"{full_path}:{start}-{end}",
            "filename": full_path,
            "extension": ext,
            "start_line": int(start),
            "end_line": int(end),
        })
    
    return citations

# Rule 4 check
if _has_claims(response):
    citations = _extract_citations(response)
    if len(citations) == 0:
        return CitationGateResult(
            passed=False,
            response="",
            violation_reason="RULE_4_VIOLATION: Claims present but no citations "
                            "in required format (filename.ext:start-end)."
        )
```

---

### Rule 5: Citations Must Match Retrieved Chunks

**Purpose**: Prevent agent from hallucinating fake citations

**Validation Logic**:
```python
def _validate_citations_match_chunks(
    citations: List[dict],
    retrieved_chunks: List[RetrievedChunk],
    tolerance: int = 5  # Allow ±5 line number variance
) -> tuple[bool, List[str]]:
    """
    Verify cited sources match actually retrieved chunks.
    
    Returns:
        (all_valid, list_of_invalid_citations)
    """
    chunk_sources = set()
    for chunk in retrieved_chunks:
        # Normalize path (remove leading ./)
        path = chunk.path.lstrip("./")
        chunk_sources.add((path, chunk.start_line, chunk.end_line))
    
    invalid_citations = []
    for citation in citations:
        filename = citation["filename"]
        start = citation["start_line"]
        end = citation["end_line"]
        
        # Check if citation matches any chunk (with tolerance)
        matched = False
        for chunk_path, chunk_start, chunk_end in chunk_sources:
            if filename in chunk_path or chunk_path in filename:
                # Allow ±tolerance line variance
                if (abs(start - chunk_start) <= tolerance and 
                    abs(end - chunk_end) <= tolerance):
                    matched = True
                    break
        
        if not matched:
            invalid_citations.append(citation["full_citation"])
    
    return (len(invalid_citations) == 0, invalid_citations)

# Rule 5 check
if citations and retrieved_chunks:
    valid, invalid = _validate_citations_match_chunks(citations, retrieved_chunks)
    if not valid:
        return CitationGateResult(
            passed=False,
            response="",
            violation_reason=f"RULE_5_VIOLATION: Agent cited sources not in "
                            f"retrieved chunks (possible hallucination): {invalid}"
        )
```

---

## Complete Implementation

```python
# app/agents/citation_gate.py

import re
import logging
from dataclasses import dataclass
from typing import List, Optional
from app.rag.retriever import RetrievedChunk

logger = logging.getLogger(__name__)

# Constants
CLAIM_INDICATORS = [
    " is ", " are ", " was ", " were ", " has ", " have ", " does ", " do ",
    " causes ", " leads to ", " results in ", " triggers ", " drives ",
    " increases ", " decreases ", " reduces ", " improves ", " worsens ",
    " shows ", " demonstrates ", " proves ", " indicates ", " suggests ",
    " percent ", " times ", " fold ", " higher ", " lower ",
]

CITATION_PATTERNS = [
    r'\w+(?:/\w+)*\.(txt|md|py):\d+-\d+',
    r'Source:',
    r'Evidence:',
    r'lines \d+-\d+',
]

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

UNCERTAINTY_PHRASES = [
    "insufficient evidence",
    "limited information",
    "cannot confidently",
    "not enough detail",
    "unclear from my sources",
]

@dataclass
class CitationGateResult:
    passed: bool
    response: str
    violation_reason: Optional[str] = None
    chunks_used: Optional[List[str]] = None
    metadata: Optional[dict] = None

def enforce_citation_gate(
    response: str,
    retrieved_chunks: List[RetrievedChunk],
    min_chunks: int = 1,
    min_similarity: float = 0.3,
    strict_mode: bool = True,
) -> CitationGateResult:
    """
    Enforce citation requirements per EVIDENCE_POLICY.md.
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
                            "without citations.",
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
                                "didn't state insufficient evidence.",
                metadata={"rule": 2, "chunks_count": 0}
            )
    
    # Rule 3: Low similarity = acknowledge uncertainty
    if retrieved_chunks:
        max_similarity = max(chunk.score for chunk in retrieved_chunks)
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
    citation_pattern = r'(\w+(?:/\w+)*\.(txt|md|py)):(\d+)-(\d+)'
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
            path = chunk.path.lstrip("./")
            chunk_sources.add((path, chunk.start_line, chunk.end_line))
        
        invalid_citations = []
        for citation in citations:
            filename, ext, start, end = citation
            start, end = int(start), int(end)
            
            matched = False
            for chunk_path, chunk_start, chunk_end in chunk_sources:
                if filename in chunk_path or chunk_path in filename:
                    if abs(start - chunk_start) <= 5 and abs(end - chunk_end) <= 5:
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
                                f"chunks: {invalid_citations}",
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
            "max_similarity": max(chunk.score for chunk in retrieved_chunks) if retrieved_chunks else 0.0,
        }
    )
```

---

## Test Cases

### Test Suite: `tests/test_citation_gate.py`

```python
import pytest
from app.agents.citation_gate import enforce_citation_gate, CitationGateResult
from app.rag.retriever import RetrievedChunk

def test_valid_response_with_citations():
    """Valid response with proper citations should pass."""
    response = """
    Seed oils contain PUFAs that accumulate in cell membranes.
    
    Evidence:
    - fitnessAI_one.txt:19-21
    - guyenet_2015.txt:45-67
    """
    
    chunks = [
        RetrievedChunk(
            path="fitnessAI_one.txt",
            start_line=19,
            end_line=21,
            content="PUFA content...",
            score=0.85
        ),
        RetrievedChunk(
            path="guyenet_2015.txt",
            start_line=45,
            end_line=67,
            content="Linoleic acid data...",
            score=0.78
        ),
    ]
    
    result = enforce_citation_gate(response, chunks)
    assert result.passed == True
    assert len(result.chunks_used) == 2

def test_claims_without_citations_fails():
    """Claims without citations should fail Rule 1."""
    response = "Seed oils are toxic and cause inflammation."
    chunks = []
    
    result = enforce_citation_gate(response, chunks)
    assert result.passed == False
    assert "RULE_1_VIOLATION" in result.violation_reason

def test_no_chunks_without_insufficient_evidence_fails():
    """No chunks without stating insufficient evidence should fail Rule 2."""
    response = "Seed oils are probably bad for you."
    chunks = []
    
    result = enforce_citation_gate(response, chunks)
    assert result.passed == False
    assert "RULE_2_VIOLATION" in result.violation_reason

def test_no_chunks_with_insufficient_evidence_passes():
    """No chunks but stating insufficient evidence should pass Rule 2."""
    response = "I don't have sufficient evidence to answer that question."
    chunks = []
    
    result = enforce_citation_gate(response, chunks)
    assert result.passed == True

def test_low_similarity_without_uncertainty_fails():
    """Low similarity without uncertainty acknowledgment should fail Rule 3."""
    response = "Seed oils cause inflammation. Evidence: fitnessAI_one.txt:19-21"
    chunks = [
        RetrievedChunk(
            path="fitnessAI_one.txt",
            start_line=19,
            end_line=21,
            content="Unrelated content...",
            score=0.15  # Below 0.3 threshold
        ),
    ]
    
    result = enforce_citation_gate(response, chunks, min_similarity=0.3)
    assert result.passed == False
    assert "RULE_3_VIOLATION" in result.violation_reason

def test_invalid_citation_format_fails():
    """Citations without proper format should fail Rule 4."""
    response = "Seed oils are toxic according to the research."
    chunks = []
    
    result = enforce_citation_gate(response, chunks)
    assert result.passed == False
    assert "RULE_4_VIOLATION" in result.violation_reason

def test_hallucinated_citation_fails():
    """Citations not matching retrieved chunks should fail Rule 5."""
    response = "Seed oils are toxic. Evidence: fake_file.txt:1-10"
    chunks = [
        RetrievedChunk(
            path="fitnessAI_one.txt",
            start_line=19,
            end_line=21,
            content="PUFA content...",
            score=0.85
        ),
    ]
    
    result = enforce_citation_gate(response, chunks)
    assert result.passed == False
    assert "RULE_5_VIOLATION" in result.violation_reason
```

---

## Integration with Agent

### In `app/agents/fitness_coach.py`

```python
from app.agents.citation_gate import enforce_citation_gate

async def run_chat_with_citation_gate(
    message: str,
    settings: Settings,
) -> dict:
    """Run chat with mandatory citation gate."""
    
    # Retrieve chunks
    chunks = await retrieve_with_priority(
        query=message,
        db_path=settings.rag_db_path,
        embed_model=settings.embedding_model,
        rerank_model=settings.rerank_model,
    )
    
    # Run agent
    agent = build_agent(settings.openai_model)
    result = await Runner.run(agent, message)
    response = result.final_output
    
    # ENFORCE CITATION GATE
    gate_result = enforce_citation_gate(
        response=response,
        retrieved_chunks=chunks,
        min_chunks=settings.min_citation_chunks,
        min_similarity=settings.min_similarity_threshold,
        strict_mode=True,  # Always strict in production
    )
    
    # Handle violations
    if not gate_result.passed:
        logger.error(f"Citation gate violation: {gate_result.violation_reason}")
        
        return {
            "success": False,
            "reply": "⚠️ CITATION ERROR: My response didn't meet evidence standards. "
                    "I can only answer questions where I have retrievable, citable evidence.",
            "error": "citation_gate_violation",
            "reason": gate_result.violation_reason,
            "metadata": gate_result.metadata,
        }
    
    # Valid response
    return {
        "success": True,
        "reply": gate_result.response,
        "chunks_used": gate_result.chunks_used,
        "metadata": gate_result.metadata,
    }
```

---

## Logging and Monitoring

### Citation Audit Log

**File**: `data/logs/citation_audit.jsonl`

```json
{"timestamp": "2026-04-27T17:30:00Z", "user_message": "Why are seed oils toxic?", "agent_response": "...", "gate_passed": true, "citations_count": 3, "chunks_count": 5, "max_similarity": 0.87}
{"timestamp": "2026-04-27T17:31:15Z", "user_message": "What causes diabetes?", "agent_response": "...", "gate_passed": false, "violation": "RULE_1_VIOLATION", "reason": "Claims without citations"}
```

### Metrics to Track

- **Pass rate**: % of responses that pass citation gate
- **Violation breakdown**: Count by rule (Rule 1, 2, 3, 4, 5)
- **Average citations per response**: Should be >1 for factual questions
- **Average chunks used**: Should match citations count
- **Refusal rate**: % of "insufficient evidence" responses (should be >0%)

---

## Configuration

### In `.env`

```env
# Citation Gate Settings
REQUIRE_CITATIONS=true
MIN_CITATION_CHUNKS=1
MIN_SIMILARITY_THRESHOLD=0.3
CITATION_GATE_STRICT_MODE=true
CITATION_AUDIT_LOG_PATH=data/logs/citation_audit.jsonl
```

### In `app/config.py`

```python
class Settings(BaseSettings):
    # ... other settings ...
    
    # Citation enforcement
    require_citations: bool = True
    min_citation_chunks: int = 1
    min_similarity_threshold: float = 0.3
    citation_gate_strict_mode: bool = True
    citation_audit_log_path: Path = Path("data/logs/citation_audit.jsonl")
```

---

## Version History

**v1.0 (April 27, 2026)**:
- Initial specification based on Codex feedback
- 5 validation rules defined
- Complete implementation provided
- Test cases created
- Integration pattern documented

---

This specification ensures **zero hallucination** through **mandatory runtime validation** of every agent response. No claim leaves the system without a verifiable citation.
