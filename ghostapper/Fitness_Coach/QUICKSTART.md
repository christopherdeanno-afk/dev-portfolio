# Quick Start

Get Fitness Coach running fast.

## 1) Install

```bash
cd ~/Desktop/Fitness_Coach
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) Configure API Key

```bash
cp .env.example .env
nano .env
```

Set at least:
```env
OPENAI_API_KEY=sk-proj-YOUR_KEY_HERE
OPENAI_MODEL=gpt-5.5
EMBEDDING_MODEL=text-embedding-3-small
RERANK_MODEL=gpt-4.1
```

## 3) Verify Setup

```bash
python3 check_setup.py
```

## 4) Build the Knowledge Index

```bash
./run.sh --index
```

## 5) Start the App

Web:
```bash
./run.sh
```
Open `http://127.0.0.1:8000`.

CLI:
```bash
./run.sh --cli
```

## Reindex Rule

After adding or editing files in `research/`, `scientific_papers/txt/`, or app/docs code, run:

```bash
./run.sh --index
```
