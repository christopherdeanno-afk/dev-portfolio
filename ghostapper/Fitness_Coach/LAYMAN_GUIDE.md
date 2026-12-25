# Fitness Coach - Simple Guide

Plain-English guide for daily use.

## What This App Does

Fitness Coach is your local AI assistant for:

- nutrition calculations
- workout generation
- research-backed explanations with citations
- remembering details you share (weight, goals, preferences)

It now has a runtime mode toggle:

- `OpenAI` (default): full tool-calling behavior
- `Local Model`: runs a small local GGUF model for chat responses

## How It Thinks

It uses three lanes each time you ask a question:

1. Recent chat lane: last turns for immediate context
2. Memory lane: older relevant messages from local memory database
3. Knowledge lane: indexed research + scientific papers + app code

Then it answers and tries to cite sources.

## If It Has No Reliable Citation

You may see an `Evidence status: UNVERIFIED` answer.

That means:
- it could not verify a solid source from indexed material
- it still gives a best-effort answer, clearly labeled as unverified

When that happens, the app can now ask if you want to teach it the answer.
If you reply in plain language, it saves your note to:

- `research/user_knowledge_notes/`

Then reindex so it becomes retrievable and citable:

```bash
./run.sh --index
```

## What To Put In `research/`

Put your own source-of-truth files in:

- `research/`

Example files already there include:
- `fitnessAI one.txt`
- `diet bs.txt`
- `diet bs 2.0.md`
- `healty_lipids_2026-04-29.txt`

After adding/editing files, reindex:

```bash
./run.sh --index
```

## Food Dataset Integration

- The full `nutrition_data_2000/` package is now inside this project.
- `track_macros` first uses built-in profiles, then falls back to `nutrition_data_2000/output/nutrition.db`.
- This improves coverage for common foods, aliases, and portion-unit conversions.

## Start and Use

1. Run the app:
```bash
./run.sh
```

2. Open:
- `http://127.0.0.1:8000`

3. Ask questions in chat.

Useful starters:
- `Calculate my macros (90kg, 180cm, 35yo, male, moderate activity)`
- `Generate a workout (in-cab, 15 minutes)`
- `Is ribeye steak carnivore approved?`
- `How does your memory work?`

## Current UI (What You Actually Have)

- main chat panel
- sidebar with:
  - message count
  - tool count
  - recent tools
  - recent cited sources
  - system info (model, rag chunks, runtime mode)
- chat mode dropdown:
  - OpenAI (default)
  - Local Model

## Memory Basics

- The app stores conversation locally in `data/db/chat_memory.sqlite`
- It can recall personal details later if relevant
- “Clear Chat” clears visible messages in browser, not server memory

## If Answers Look Stale

1. Add/update files in `research/` or `scientific_papers/txt/`
2. Reindex:
```bash
./run.sh --index
```
3. Restart app:
```bash
./run.sh
```
