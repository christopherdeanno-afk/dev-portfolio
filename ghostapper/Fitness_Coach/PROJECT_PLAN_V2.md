ARCHIVE NOTE (2026-04-29): This is a historical planning/status artifact and may contain outdated implementation details.
Use README.md, QUICKSTART.md, USER_MANUAL.md, and TECHNICAL_README.md for current behavior.

# Fitness Coach - Implementation Plan V2

**Revised based on Codex feedback (April 27, 2026)**

**Key Changes from V1**:
- ✅ Vertical slice approach (Chat → Retrieve → Cite FIRST)
- ✅ Explicit citation enforcement mechanisms
- ✅ Realistic timeline (30-40 hours, not 11-17)
- ✅ Evidence policy integration
- ✅ Removed "copy from Budget Coach" assumptions
- ✅ Domain-specific rebuild from scratch

---

## Project Philosophy

### Core Commitment: Zero Hallucination

**Every factual claim MUST be backed by retrievable evidence.**

This isn't aspirational - it's enforced at the code level through **citation gates** (see `EVIDENCE_POLICY.md`).

### Vertical Slice Strategy

**Build ONE complete flow before adding breadth:**

```
User Question → Embed Query → Retrieve Chunks → Rerank → 
Enforce Citation Gate → Generate Response with Citations → Display
```

Once this works perfectly for ONE domain (nutrition science), expand to workouts, recipes, etc.

**Why**: Proves the core value proposition (provable answers) before building features.

---

## Implementation Phases (Revised)

### PHASE 0: Evidence Foundation (NEW)
**Duration**: 2-3 hours
**Status**: ⏳ IN PROGRESS

#### 0.1 Evidence Policy Documentation ✅
**File**: `EVIDENCE_POLICY.md`
**Status**: COMPLETE

Defines:
- Source priority hierarchy (your research > papers > USDA > code)
- Citation requirements by claim type
- Contradiction handling
- Refusal scenarios
- Citation gate enforcement logic

#### 0.2 Citation Enforcement Specification
**File**: `CITATION_ENFORCEMENT.md`
**Status**: TODO

Technical spec for:
- `enforce_citation_gate()` function signature
- Validation rules (min chunks, min similarity, citation format)
- Error handling and logging
- Test cases

#### 0.3 Update Core Documentation
**Files**: `README.md`, `TECHNICAL_README.md`
**Status**: TODO

Add references to:
- Evidence policy
- Citation gates
- Vertical slice approach

---

### PHASE 1: Vertical Slice - Nutrition Q&A (PRIORITY 1)
**Duration**: 8-10 hours
**Goal**: Prove Chat → Retrieve → Cite works for ONE domain

#### 1.1 Configuration System
**File**: `app/config.py`
**Duration**: 30 minutes

```python
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    # API
    openai_api_key: str
    
    # Models
    openai_model: str = "gpt-5.5"
    embedding_model: str = "text-embedding-3-small"
    rerank_model: str = "gpt-5.4-mini"
    
    # Paths
    data_dir: Path = Path("data")
    rag_db_path: Path = Path("data/db/rag_index.sqlite")
    chat_memory_db_path: Path = Path("data/db/chat_memory.sqlite")
    
    # Citation enforcement
    min_citation_chunks: int = 1
    min_similarity_threshold: float = 0.3
    require_citations: bool = True  # ALWAYS True in production
    
    class Config:
        env_file = ".env"
```

**Test**: Load settings, verify API key present

---

#### 1.2 RAG Indexer (Rebuild from Scratch)
**File**: `app/rag/indexer.py`
**Duration**: 2 hours

**DO NOT copy from Budget Coach** - rebuild with fitness domain assumptions:

```python
# Fitness-specific file filtering
INCLUDE_DIRS = {
    "research",           # Your research files
    "scientific_papers",  # Downloaded papers
    "app",               # Self-awareness
}

INCLUDE_EXTS = {
    ".txt",   # Research files
    ".md",    # Markdown docs
    ".py",    # App code
}

# Fitness-specific metadata tagging
def _tag_chunk(file_path: Path, content: str) -> dict:
    """
    Tag chunks with domain-specific metadata.
    """
    tags = {
        "source_tier": None,  # 1-5 per EVIDENCE_POLICY.md
        "domain": None,       # nutrition, policy, economics, code
        "claim_type": None,   # science, calculation, feature
    }
    
    # Tier 1: Your research
    if "research/" in str(file_path):
        tags["source_tier"] = 1
        if "diet" in file_path.name.lower():
            tags["domain"] = "nutrition_policy"
        elif "economic" in file_path.name.lower():
            tags["domain"] = "economics"
        elif "fitness" in file_path.name.lower():
            tags["domain"] = "fitness_architecture"
    
    # Tier 2: Scientific papers
    elif "scientific_papers/" in str(file_path):
        tags["source_tier"] = 2
        tags["domain"] = "peer_reviewed_science"
    
    # Tier 4: App code
    elif "app/" in str(file_path):
        tags["source_tier"] = 4
        tags["domain"] = "app_code"
        tags["claim_type"] = "feature"
    
    return tags
```

**Key Differences from Budget Coach**:
- Metadata tagging for source priority
- Domain classification for retrieval filtering
- No budget-specific assumptions

**Test**: Index research/ folder, verify chunks have correct tier tags

---

#### 1.3 RAG Retriever (Rebuild with Priority Filtering)
**File**: `app/rag/retriever.py`
**Duration**: 2 hours

```python
async def retrieve_with_priority(
    query: str,
    db_path: Path,
    embed_model: str,
    rerank_model: str,
    domain_filter: str | None = None,
    top_k: int = 5,
    prefilter_k: int = 20,
) -> list[RetrievedChunk]:
    """
    Retrieve chunks with source priority enforcement.
    
    1. Embed query
    2. Cosine similarity search (top 20)
    3. Filter by domain if specified
    4. Sort by source_tier (Tier 1 first)
    5. LLM rerank within each tier
    6. Return top 5 overall
    """
    # Standard retrieval
    chunks = rag_index.list_chunks()
    query_emb = _embed_query(client, embed_model, query)
    
    # Score all chunks
    scored = []
    for chunk in chunks:
        emb = json.loads(chunk["embedding"])
        score = _cosine_similarity(query_emb, emb)
        scored.append((score, chunk))
    
    # Top 20 by similarity
    scored.sort(key=lambda x: x[0], reverse=True)
    candidates = [c for _, c in scored[:prefilter_k]]
    
    # Filter by domain if specified
    if domain_filter:
        candidates = [
            c for c in candidates 
            if c.get("domain") == domain_filter
        ]
    
    # Group by source tier
    by_tier = {}
    for chunk in candidates:
        tier = chunk.get("source_tier", 5)
        if tier not in by_tier:
            by_tier[tier] = []
        by_tier[tier].append(chunk)
    
    # Rerank within each tier, prioritize Tier 1
    reranked = []
    for tier in sorted(by_tier.keys()):
        tier_chunks = by_tier[tier]
        tier_reranked = await rerank_chunks(query, tier_chunks, rerank_model)
        reranked.extend(tier_reranked)
    
    return reranked[:top_k]
```

**Key Differences from Budget Coach**:
- Source tier prioritization
- Domain filtering
- Tier-aware reranking

**Test**: Query "seed oils", verify Tier 1 (your research) appears before Tier 2 (papers)

---

#### 1.4 Citation Gate Enforcement
**File**: `app/agents/citation_gate.py`
**Duration**: 1.5 hours

```python
from dataclasses import dataclass
from app.rag.retriever import RetrievedChunk

@dataclass
class CitationGateResult:
    passed: bool
    response: str
    violation_reason: str | None = None
    chunks_used: list[str] | None = None

def enforce_citation_gate(
    response: str,
    retrieved_chunks: list[RetrievedChunk],
    min_chunks: int = 1,
    min_similarity: float = 0.3,
) -> CitationGateResult:
    """
    Enforce EVIDENCE_POLICY.md citation requirements.
    
    Validation Rules:
    1. If response has claims, it MUST have citations
    2. If no chunks retrieved, response MUST say "insufficient evidence"
    3. If chunks have low similarity, response MUST acknowledge uncertainty
    4. Citations MUST match format: "filename.ext:start-end"
    """
    # Detect factual claims
    claim_indicators = [
        " is ", " are ", " causes ", " leads to ", " results in ",
        " increases ", " decreases ", " shows ", " demonstrates ",
        " according to ", " evidence ", " study ", " research "
    ]
    has_claims = any(indicator in response.lower() for indicator in claim_indicators)
    
    # Detect citations
    citation_patterns = [
        r'\w+\.(txt|md|py):\d+-\d+',  # file.ext:10-20
        r'Source:',
        r'Evidence:',
        r'lines \d+-\d+',
    ]
    import re
    has_citations = any(re.search(pattern, response) for pattern in citation_patterns)
    
    # Rule 1: Claims require citations
    if has_claims and not has_citations:
        return CitationGateResult(
            passed=False,
            response="",
            violation_reason="Response contains factual claims without citations. "
                           "Every claim must cite source file and line numbers."
        )
    
    # Rule 2: No chunks = must state insufficient evidence
    if len(retrieved_chunks) == 0:
        insufficient_stated = "insufficient evidence" in response.lower() or \
                            "don't have" in response.lower() or \
                            "cannot answer" in response.lower()
        if not insufficient_stated:
            return CitationGateResult(
                passed=False,
                response="",
                violation_reason="No chunks retrieved but agent didn't state insufficient evidence. "
                               "Agent must explicitly acknowledge knowledge gaps."
            )
    
    # Rule 3: Low similarity = acknowledge uncertainty
    if retrieved_chunks:
        max_sim = max(chunk.score for chunk in retrieved_chunks)
        if max_sim < min_similarity:
            uncertainty_stated = "insufficient evidence" in response.lower() or \
                               "limited information" in response.lower() or \
                               "cannot confidently" in response.lower()
            if not uncertainty_stated:
                return CitationGateResult(
                    passed=False,
                    response="",
                    violation_reason=f"Low chunk relevance (max {max_sim:.2f}) but agent "
                                   f"didn't acknowledge uncertainty."
                )
    
    # Rule 4: Extract and validate citation format
    citations_found = re.findall(r'(\w+\.(txt|md|py):(\d+)-(\d+))', response)
    if has_claims and len(citations_found) == 0:
        return CitationGateResult(
            passed=False,
            response="",
            violation_reason="Citations present but not in required format: filename.ext:start-end"
        )
    
    # All rules passed
    return CitationGateResult(
        passed=True,
        response=response,
        chunks_used=[f"{c.path}:{c.start_line}-{c.end_line}" for c in retrieved_chunks]
    )
```

**Test Cases**:
- ✅ Valid response with citations → Pass
- ❌ Claims without citations → Fail
- ❌ No chunks, no "insufficient evidence" → Fail
- ❌ Low similarity, no uncertainty → Fail
- ✅ "I don't have evidence" response → Pass

---

#### 1.5 Minimal Agent (Nutrition Q&A Only)
**File**: `app/agents/fitness_coach.py`
**Duration**: 2 hours

```python
from agents import Agent, Runner, function_tool, RunContextWrapper
from app.agents.citation_gate import enforce_citation_gate
from app.rag.retriever import retrieve_with_priority

BASE_INSTRUCTIONS = """
Identity
You are Fitness Coach: a nutrition science expert specializing in 
carnivore diet and metabolic health for truck drivers.

MANDATORY CITATION REQUIREMENTS
1. Every factual claim MUST cite: filename.ext:start-end
2. If no evidence retrieved, say: "I don't have sufficient evidence"
3. Source priority: User research > Scientific papers > USDA data
4. Never guess, speculate, or use general knowledge
5. Format: "Evidence: fitnessAI_one.txt:19-21"

FORBIDDEN
- Claims without citations
- "I think..." or "Probably..."
- Ignoring retrieved chunks

Your responses will be validated by a citation gate. Violations are rejected.

Current Scope (Phase 1)
- Nutrition science questions only
- No workout generation yet
- No meal planning yet
- No macro tracking yet
"""

@function_tool
def search_knowledge_base(
    context: RunContextWrapper,
    query: str,
    domain: str = "nutrition_policy"
) -> dict:
    """
    Search knowledge base for evidence.
    Returns chunks with source citations.
    """
    chunks = await retrieve_with_priority(
        query=query,
        db_path=context.settings.rag_db_path,
        embed_model=context.settings.embedding_model,
        rerank_model=context.settings.rerank_model,
        domain_filter=domain,
    )
    
    return {
        "chunks_found": len(chunks),
        "evidence": [
            {
                "source": f"{c.path}:{c.start_line}-{c.end_line}",
                "content": c.content[:200] + "..." if len(c.content) > 200 else c.content,
                "tier": c.metadata.get("source_tier"),
            }
            for c in chunks
        ]
    }

def build_agent(model: str) -> Agent:
    return Agent(
        name="Fitness Coach (Phase 1: Nutrition Q&A)",
        instructions=BASE_INSTRUCTIONS,
        model=model,
        tools=[search_knowledge_base],  # Only 1 tool in Phase 1
    )

async def run_chat_with_citation_gate(
    message: str,
    settings: Settings,
) -> dict:
    """
    Run chat with mandatory citation gate enforcement.
    """
    agent = build_agent(settings.openai_model)
    
    # Retrieve chunks for context
    chunks = await retrieve_with_priority(
        query=message,
        db_path=settings.rag_db_path,
        embed_model=settings.embedding_model,
        rerank_model=settings.rerank_model,
        domain_filter="nutrition_policy",
    )
    
    # Run agent
    result = await Runner.run(agent, message)
    response = result.final_output
    
    # Enforce citation gate
    gate_result = enforce_citation_gate(
        response=response,
        retrieved_chunks=chunks,
        min_chunks=settings.min_citation_chunks,
        min_similarity=settings.min_similarity_threshold,
    )
    
    if not gate_result.passed:
        # Log violation
        logger.warning(f"Citation gate violation: {gate_result.violation_reason}")
        
        # Return error
        return {
            "success": False,
            "reply": "⚠️ CITATION ERROR: My response didn't meet evidence standards. "
                    "I can only answer questions where I have retrievable evidence.",
            "error": "citation_gate_violation",
            "reason": gate_result.violation_reason,
        }
    
    # Valid response
    return {
        "success": True,
        "reply": gate_result.response,
        "chunks_used": gate_result.chunks_used,
    }
```

**Key Differences from Budget Coach**:
- Single domain focus (nutrition)
- Citation gate integrated into flow
- Explicit tool for knowledge base search
- No budget-specific tools

**Test**: Ask "Why are seed oils toxic?" → Verify citations present and correct

---

#### 1.6 Minimal FastAPI Backend
**File**: `app/main.py`
**Duration**: 1 hour

```python
from fastapi import FastAPI, HTTPException
from app.config import Settings
from app.agents.fitness_coach import run_chat_with_citation_gate

app = FastAPI(title="Fitness Coach - Phase 1: Nutrition Q&A")
settings = Settings()

@app.get("/")
def index():
    return {
        "app": "Fitness Coach",
        "phase": "1 - Nutrition Q&A Only",
        "status": "Citation gate enforced",
        "available_endpoints": ["/api/chat", "/api/status"]
    }

@app.get("/api/status")
def status():
    from app.rag.indexer import RagIndex
    rag_index = RagIndex(settings.rag_db_path)
    
    return {
        "model": settings.openai_model,
        "embedding_model": settings.embedding_model,
        "rag_chunks": rag_index.count(),
        "citation_gate_enabled": settings.require_citations,
        "phase": "1 - Nutrition Q&A",
    }

@app.post("/api/chat")
async def chat(payload: dict):
    message = payload.get("message", "").strip()
    if not message:
        raise HTTPException(400, "Message required")
    
    result = await run_chat_with_citation_gate(
        message=message,
        settings=settings,
    )
    
    return result
```

**Test**: 
- `GET /` → Returns phase info
- `GET /api/status` → Returns chunk count
- `POST /api/chat` with "Why carnivore?" → Returns cited response

---

#### 1.7 Minimal CLI Interface (No Web UI Yet)
**File**: `app/cli.py`
**Duration**: 30 minutes

```python
import asyncio
from app.config import Settings
from app.agents.fitness_coach import run_chat_with_citation_gate

async def main():
    settings = Settings()
    print("Fitness Coach - Phase 1: Nutrition Q&A")
    print("Citation gate enforced. Type 'quit' to exit.\n")
    
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ["quit", "exit"]:
            break
        
        result = await run_chat_with_citation_gate(
            message=user_input,
            settings=settings,
        )
        
        if result["success"]:
            print(f"\nAgent: {result['reply']}\n")
            if result.get("chunks_used"):
                print(f"Sources: {', '.join(result['chunks_used'])}\n")
        else:
            print(f"\n❌ {result['reply']}")
            print(f"Reason: {result['reason']}\n")

if __name__ == "__main__":
    asyncio.run(main())
```

**Test**: Run `python -m app.cli`, ask nutrition questions

---

### PHASE 1 COMPLETION CRITERIA

Before moving to Phase 2, verify:

- [ ] **Indexing works**: Research files chunked, embedded, stored with tier tags
- [ ] **Retrieval works**: Queries return relevant chunks, Tier 1 prioritized
- [ ] **Citation gate works**: Invalid responses rejected, valid responses pass
- [ ] **Agent works**: Answers nutrition questions with proper citations
- [ ] **CLI works**: Can chat via command line
- [ ] **FastAPI works**: Can chat via HTTP API

**Test Suite**:
```bash
# 1. Index knowledge base
python -m app.rag.indexer

# 2. Test retrieval
python -m app.rag.test_retrieval

# 3. Test citation gate
python -m app.agents.test_citation_gate

# 4. Test agent
python -m app.agents.test_fitness_coach

# 5. Run CLI
python -m app.cli

# 6. Run API
uvicorn app.main:app --reload
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Why are seed oils toxic?"}'
```

**Expected Output**:
```json
{
  "success": true,
  "reply": "Seed oils contain polyunsaturated fatty acids (PUFAs)...\n\nEvidence:\n- fitnessAI_one.txt:19-21\n- guyenet_2015.txt:45-67",
  "chunks_used": ["fitnessAI_one.txt:19-21", "guyenet_2015.txt:45-67"]
}
```

---

## PHASE 2: Expand Domains (After Phase 1 Works)
**Duration**: 8-10 hours
**Status**: ⏸️ NOT STARTED

### 2.1 Add Macro Calculation Tools
- `calculate_protein_target(weight_kg)`
- `track_macros(food_items)`
- USDA database integration

### 2.2 Add Workout Generation
- Workout database creation
- `generate_workout(location, duration, equipment, level)`
- Citation of workout sources

### 2.3 Add Meal Planning
- Recipe database creation
- `suggest_meal(time, equipment, protein_target)`
- 12V cooking focus

**Each domain gets same treatment**:
1. Build knowledge base
2. Create domain-specific tools
3. Test citation gate enforcement
4. Verify source priority

---

## PHASE 3: Chat Memory (After Domains Work)
**Duration**: 4-5 hours
**Status**: ⏸️ NOT STARTED

### 3.1 Chat Memory Index
- Store user messages + agent responses
- Embed both
- SQLite storage

### 3.2 Chat Memory Retrieval
- Semantic search over history
- Reranking
- 365-day window

### 3.3 Memory Integration
- Inject into agent context
- Remember user stats (height, weight, goals)
- Recall past preferences

---

## PHASE 4: Web UI (After Core Features Work)
**Duration**: 6-8 hours
**Status**: ⏸️ NOT STARTED

### 4.1 HTML Template
- Chat interface
- Status display
- Model selector

### 4.2 JavaScript Frontend
- Message handling
- Citation display
- Error handling

### 4.3 CSS Styling
- Clean, minimal design
- Mobile-friendly

---

## PHASE 5: Content Creation
**Duration**: 6-8 hours
**Status**: ⏸️ NOT STARTED

### 5.1 Recipe Database
- 10 carnivore recipes
- 5 keto recipes
- Air fryer, slow cooker, hot plate

### 5.2 Workout Database
- 10 in-cab exercises
- 10 catwalk exercises
- 10 parking lot exercises
- 10 resistance band exercises

### 5.3 Scientific Papers
- Download via `app/services/paper_downloader.py`
- Convert to text
- Index with Tier 2 tags

---

## PHASE 6: Testing & Refinement
**Duration**: 4-6 hours
**Status**: ⏸️ NOT STARTED

### 6.1 Unit Tests
- Test each component in isolation

### 6.2 Integration Tests
- Test full flow end-to-end

### 6.3 Citation Audit
- Review logs for violations
- Verify source priority
- Check refusal rate

---

## Revised Timeline

### Realistic Estimates

**Phase 0**: Evidence Foundation - **2-3 hours** ✅ (50% complete)
**Phase 1**: Vertical Slice (Nutrition Q&A) - **8-10 hours** ⏳
**Phase 2**: Expand Domains - **8-10 hours** ⏸️
**Phase 3**: Chat Memory - **4-5 hours** ⏸️
**Phase 4**: Web UI - **6-8 hours** ⏸️
**Phase 5**: Content Creation - **6-8 hours** ⏸️
**Phase 6**: Testing - **4-6 hours** ⏸️

**Total**: **38-50 hours** (vs original 11-17 hour estimate)

### Why More Realistic

- Building from scratch, not copying Budget Coach
- Citation gate enforcement adds complexity
- Domain-specific adaptations take time
- Testing and refinement properly scoped
- Content creation is labor-intensive

---

## Success Criteria (Revised)

### Phase 1 Success = Provable Nutrition Q&A

✅ **Functional**:
- User asks nutrition question
- System retrieves relevant chunks
- Agent generates response with citations
- Citation gate validates response
- User sees cited answer or "insufficient evidence"

✅ **Quality**:
- Zero hallucinations (citation gate enforced)
- Source priority respected (Tier 1 first)
- Contradictions acknowledged
- Knowledge gaps admitted
- Fast (<5 seconds)

✅ **Verifiable**:
- Every claim has file:line citation
- Citations are accurate (can be manually checked)
- Refusals are appropriate
- Logs show citation compliance

### Full Success = All Domains with Same Quality

- Nutrition ✅
- Macros ⏸️
- Workouts ⏸️
- Meals ⏸️
- Self-awareness ⏸️

---

## Anti-Patterns to Avoid

### ❌ Don't Copy Budget Coach Blindly

**Why**: Budget domain ≠ Fitness domain

**Instead**: Understand the pattern, rebuild for fitness

**Example**:
- Budget Coach: `categorize_transaction()`
- Fitness Coach: `approve_food()` ← Different logic, different domain

### ❌ Don't Build Breadth Before Depth

**Why**: Unproven core value proposition

**Instead**: Prove Chat → Retrieve → Cite works for ONE domain first

**Example**:
- ❌ Build macros + workouts + meals simultaneously
- ✅ Build nutrition Q&A perfectly, then expand

### ❌ Don't Skip Citation Gate

**Why**: Defeats the entire purpose (zero hallucination)

**Instead**: Enforce at every response

**Example**:
- ❌ "I'll add citation gate later"
- ✅ Citation gate in Phase 1, tested thoroughly

### ❌ Don't Underestimate Timeline

**Why**: Leads to rushed, buggy implementation

**Instead**: Use realistic estimates, deliver quality

**Example**:
- ❌ "11-17 hours total"
- ✅ "38-50 hours total"

---

## Next Immediate Actions

### Today (April 27, 2026)

1. ✅ **Create EVIDENCE_POLICY.md** (DONE)
2. ⏳ **Create CITATION_ENFORCEMENT.md** (IN PROGRESS)
3. ⏳ **Implement `app/config.py`**
4. ⏳ **Implement `app/rag/indexer.py`** (from scratch)
5. ⏳ **Test indexing on research/ folder**

### This Week

1. Complete Phase 1.2-1.7 (RAG + Agent + Citation Gate)
2. Test vertical slice end-to-end
3. Verify citation gate catches violations
4. Document any issues in logs

### Next Week

1. Expand to Phase 2 (Macros, Workouts, Meals)
2. Build content databases
3. Test each domain with citation gate

---

## Monitoring Progress

### Daily Checklist

- [ ] Code written today passes citation gate tests
- [ ] No "copy from Budget Coach" without domain adaptation
- [ ] Vertical slice focus maintained (no breadth creep)
- [ ] Timeline estimates updated if needed
- [ ] Documentation updated

### Weekly Review

- [ ] Phase completion criteria met
- [ ] Citation compliance >95%
- [ ] Source priority respected
- [ ] Refusal rate >0% (means agent is honest about limits)
- [ ] No hallucinations detected

---

## Version History

**V1 (April 27, 2026 - Morning)**:
- Original plan
- 11-17 hour estimate
- "Copy from Budget Coach" approach
- Breadth-first strategy

**V2 (April 27, 2026 - Evening)**:
- Revised based on Codex feedback
- 38-50 hour realistic estimate
- Vertical slice approach (Chat → Retrieve → Cite first)
- Explicit citation enforcement
- Evidence policy integration
- Domain-specific rebuild from scratch
- Phase 0 added for evidence foundation

---

This plan prioritizes **proving the core value proposition** (zero hallucination through citation gates) before building features. Quality over speed. Depth over breadth.
