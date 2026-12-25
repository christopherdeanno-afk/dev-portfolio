#!/usr/bin/env bash
set -euo pipefail

ROOT="/home/deanno/Desktop/GhostApper"
PLAYBOOKS="$ROOT/00_GHOSTAPPER_PLAYBOOKS"
OUT="$PLAYBOOKS/generated"
mkdir -p "$OUT"

TS_LOCAL="$(date '+%Y-%m-%d %H:%M:%S %Z')"
TS_UTC="$(date -u '+%Y-%m-%d %H:%M:%S UTC')"

# Common prune paths for docs intended for operators (avoid vendor/runtime noise)
PRUNE_EXPR=(
  -path "$ROOT/.git" -o
  -path "$ROOT/*/.git" -o
  -path "$ROOT/*/*/.git" -o
  -path "*/node_modules" -o
  -path "*/.venv" -o
  -path "*/.astro" -o
  -path "*/__pycache__" -o
  -path "*/dist" -o
  -path "*/build" -o
  -path "*/.next" -o
  -path "*/.cache"
)

# Workspace stats
TOTAL_DIRS=$(find "$ROOT" -type d 2>/dev/null | wc -l | tr -d ' ')
TOTAL_FILES=$(find "$ROOT" -type f 2>/dev/null | wc -l | tr -d ' ')
TOTAL_DOCS_ALL=$(find "$ROOT" -type f \( -name '*.md' -o -name '*.txt' \) 2>/dev/null | wc -l | tr -d ' ')
FILTERED_DOCS=$(find "$ROOT" \( "${PRUNE_EXPR[@]}" \) -prune -o -type f \( -name '*.md' -o -name '*.txt' \) -print 2>/dev/null | wc -l | tr -d ' ')

{
  echo "# Workspace Stats"
  echo
  echo "Generated: $TS_LOCAL ($TS_UTC)"
  echo "Root: $ROOT"
  echo
  echo "- Total directories: $TOTAL_DIRS"
  echo "- Total files: $TOTAL_FILES"
  echo "- Total doc-like files (md/txt, full scan): $TOTAL_DOCS_ALL"
  echo "- Doc-like files after pruning vendor/runtime paths: $FILTERED_DOCS"
  echo
  echo "## Top-level size report"
  echo
  echo '```text'
  du -sh "$ROOT"/* 2>/dev/null | sort -h
  echo '```'
} > "$OUT/WORKSPACE_STATS.md"

# Top-level tree (depth 2)
{
  echo "# Workspace Top-Level Tree (Depth 2)"
  echo
  echo "Generated: $TS_LOCAL"
  echo
  echo '```text'
  find "$ROOT" -maxdepth 2 -type d | sort
  echo '```'
} > "$OUT/WORKSPACE_TOP_LEVEL_TREE.md"

# Top-level folder inventory with immediate file counts
{
  echo "# Top-Level Folder Inventory"
  echo
  echo "Generated: $TS_LOCAL"
  echo
  for d in "$ROOT"/*; do
    [ -d "$d" ] || continue
    name=$(basename "$d")
    files=$(find "$d" -type f 2>/dev/null | wc -l | tr -d ' ')
    docs=$(find "$d" \( "${PRUNE_EXPR[@]}" \) -prune -o -type f \( -name '*.md' -o -name '*.txt' \) -print 2>/dev/null | wc -l | tr -d ' ')
    size=$(du -sh "$d" 2>/dev/null | awk '{print $1}')
    echo "- $name"
    echo "  size: $size | files: $files | docs(filtered): $docs"
  done
} > "$OUT/TOP_LEVEL_FOLDER_INVENTORY.md"

# Filtered documentation catalog for operator-relevant docs
{
  echo "# Workspace Doc Catalog (Filtered)"
  echo
  echo "Generated: $TS_LOCAL"
  echo "Prunes: .git, node_modules, .venv, dist/build/.next/.astro/cache, __pycache__"
  echo
  find "$ROOT" \( "${PRUNE_EXPR[@]}" \) -prune -o -type f \( -name '*.md' -o -name '*.txt' \) -print 2>/dev/null | sort
} > "$OUT/WORKSPACE_DOC_CATALOG.md"

# RunPod/connection breadcrumb extract
{
  echo "# Runtime Connection Breadcrumbs"
  echo
  echo "Generated: $TS_LOCAL"
  echo
  rg -n -i "runpod|ssh|port|proxy.runpod|pod id|healthz|8080" "$ROOT/00_GHOSTAPPER_PLAYBOOKS" "$ROOT/01_Projects" "$ROOT/Sensitives" 2>/dev/null || true
} > "$OUT/RUNTIME_CONNECTION_BREADCRUMBS.md"

echo "Generated docs in: $OUT"
