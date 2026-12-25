# Fitness Coach - File Index

Updated: April 29, 2026

This index reflects the current active project layout.

## Scope

Counts below exclude:
- `.venv/`
- `temp_audit_2026-04-29/`
- runtime caches where practical

## High-Value Files

Start here:

- `README.md`
- `QUICKSTART.md`
- `LAYMAN_GUIDE.md`
- `USER_MANUAL.md`
- `TECHNICAL_README.md`

Runtime entry points:

- `run.sh`
- `app/main.py`
- `app/cli.py`
- `app/agents/fitness_coach_v2.py`

Retrieval/memory core:

- `app/rag/indexer.py`
- `app/rag/retriever.py`
- `app/rag/prompt_packer.py`
- `app/rag/chat_index.py`
- `app/rag/chat_retriever.py`
- `app/agents/citation_gate.py`

## Corpus Paths

User truth corpus:

- `research/`
  - `diet bs.txt`
  - `diet bs 2.md`
  - `diet bs 2.0.md`
  - `economic lies.txt`
  - `first viewpoint_diet evolution.txt`
  - `second viewpoint_diet evolution.md`
  - `fitnessAI one.txt`
  - `healty_lipids_2026-04-29.txt`

Scientific text corpus:

- `scientific_papers/txt/`
  - `adipose_linoleic_acid_2015.txt`
  - `energy_model_insulin_resistance_2025.txt`
  - `membrane_lipid_replacement_2021.txt`
  - `rapeseed_canola_shrsp_2022.txt`
  - `soybean_oil_testosterone_leydig_2021.txt`

## App Code Map

`app/agents/`
- `fitness_coach_v2.py` main orchestrator (context lanes, tools, gate, persistence)
- `citation_gate.py` evidence validation
- `rag_reranker.py` query chunk cross-rerank
- `memory_reranker.py` memory snippet rerank
- `app_brain.py` legacy helper/context text

`app/rag/`
- `indexer.py` scanner/chunker/embedding builder + FTS5 index
- `retriever.py` hybrid retrieval (semantic + BM25 + rerank)
- `prompt_packer.py` context packing
- `chat_index.py` chat memory persistence + migration
- `chat_retriever.py` recent + semantic memory retrieval

`app/services/`
- `nutrition.py` nutrition functions
- `workouts.py` workout functions

`app/static/` + `app/templates/`
- `index.html`, `style.css`, `app.js`

## Data/Runtime

- `data/db/rag_index.sqlite` retrieval index
- `data/db/chat_memory.sqlite` conversation memory
- `data/logs/` logs

## Notes

- Historical planning/status docs remain in root for recordkeeping.
- For operational truth, use the docs listed under “High-Value Files”.
