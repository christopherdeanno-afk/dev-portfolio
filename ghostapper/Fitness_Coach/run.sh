#!/bin/bash

# Fitness Coach - Launch Script

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Activate virtual environment
if [ ! -d ".venv" ]; then
    echo -e "${RED}Error: Virtual environment not found${NC}"
    echo "Run: python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

source .venv/bin/activate

# Check for .env file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    echo "Copying .env.example to .env..."
    cp .env.example .env
    echo -e "${RED}Please edit .env and add your OpenAI API key${NC}"
    exit 1
fi

# Load environment variables from .env
set -a
source .env
set +a

# Parse arguments
if [ "$1" == "--index" ]; then
    echo -e "${GREEN}Building knowledge base index...${NC}"
    python3 -c "
from app.rag.indexer import build_index
from pathlib import Path
import os

# Build index
print('Indexing knowledge base...')
root = Path('.')
db_path = Path('data/db/rag_index.sqlite')
embed_model = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')
count = build_index(root, db_path, embed_model)
print(f'✓ Indexed {count} chunks')
"
    echo -e "${GREEN}✓ Index complete${NC}"
    exit 0
fi

if [ "$1" == "--cli" ]; then
    echo -e "${GREEN}Starting CLI mode...${NC}"
    python3 -m app.cli
    exit 0
fi

# Start the web server
echo -e "${GREEN}Starting Fitness Coach API server...${NC}"
echo "Open http://127.0.0.1:8000 in your browser"
echo "API docs: http://127.0.0.1:8000/docs"
echo "Press Ctrl+C to stop"
echo ""
echo "TIP: Run './run.sh --cli' for command-line chat"
echo ""

RELOAD_ARGS=(
    --reload
    --reload-dir app
    --reload-exclude ".venv/*"
    --reload-exclude "__pycache__/*"
    --reload-exclude "*.pyc"
    --reload-exclude "share_export_*/*"
    --reload-exclude "*.tar.gz"
    --reload-exclude "temp_*/*"
)

uvicorn app.main:app --host 127.0.0.1 --port 8000 "${RELOAD_ARGS[@]}"
