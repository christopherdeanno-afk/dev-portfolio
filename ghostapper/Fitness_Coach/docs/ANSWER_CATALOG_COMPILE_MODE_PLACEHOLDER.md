# Answer Catalog Compile Mode (Placeholder)

Status: Draft placeholder for future implementation  
Date: 2026-04-30  
Owner: Christopher + Codex

## Goal

Create a third runtime mode where the app answers from a curated local pool of prebuilt responses generated at compile time from trusted chat logs.

## Core Idea

1. Collect logs from normal OpenAI-powered app usage (queries, answers, citations, tools, gate results).
2. On a manual compile step, use OpenAI to generate a canonical answer plus 10 sample variants per approved query.
3. Store those outputs locally as an "answer catalog".
4. At runtime, retrieve from that catalog first, then optionally rerank locally.
5. Fall back to live OpenAI when no confident catalog match exists.

Tiny local model role: optional and minimal (query normalization or lightweight rerank only).

## Why This Is A Good Idea

- Reduces repeated token cost for common questions.
- Speeds up repeat answers.
- Keeps your app voice/style consistent.
- Lets you curate quality offline before shipping answers.
- Creates a durable local memory bank aligned with your truth sources.

## Risks To Manage

- Stale or wrong compiled answers if source truth changes.
- Variant drift (wording that changes claims).
- Over-matching wrong query to wrong canned answer.
- False confidence if retrieval threshold is too low.

## Guardrails (Required)

- Compile only from trusted rows (`citation_gate=passed` and/or human-approved).
- Keep one canonical factual answer; variants can change wording, not facts.
- Validate every generated variant with citation gate before saving.
- Stamp every catalog entry with provenance (source log ids, source citations, compile version/date).
- If confidence is low at runtime, do not force a canned answer; fallback to live model.

## Proposed Modes

- `openai_only`: existing behavior.
- `catalog_first`: use compiled catalog first, then fallback to OpenAI.
- `local_only` (optional later): catalog + local helper model only, no OpenAI fallback.

## Placeholder Data Model

Tables (or JSONL equivalents):

- `chat_round_log`
  - `id, ts, mode, query, answer, citations_json, tools_json, gate_status, approved`
- `answer_catalog`
  - `id, query_key, intent, slots_json, answer_text, citations_json, variant_index, canonical_bool, source_log_id, compile_version, quality_score`
- `compile_runs`
  - `id, ts, model, input_rows, output_rows, rejected_rows, notes`

## Compile Pipeline (Future)

1. Select approved log rows.
2. Normalize and deduplicate queries.
3. Generate canonical + 10 sample variants.
4. Citation-check and policy-check all outputs.
5. Save passing variants to catalog.
6. Build retrieval index over catalog.
7. Emit compile report (coverage, rejects, risks).

## Runtime Retrieval (Future)

1. Exact `query_key` match.
2. BM25/embedding nearest neighbors.
3. Optional local rerank.
4. Return highest-confidence catalog answer.
5. Fallback to OpenAI if below threshold.

## Deferred Implementation Plan

Not implemented yet. We will test this in a later phase.

Planned phases:

- Phase 1: logging schema + capture hooks
- Phase 2: manual compile command
- Phase 3: catalog-first runtime mode
- Phase 4: optional tiny-model helper

## Exit Criteria For Future Test

- At least 100 approved log queries compiled.
- >=90% citation-valid catalog outputs.
- Measurable latency and token-cost reduction on repeated queries.
- No regression on citation safety behavior.
