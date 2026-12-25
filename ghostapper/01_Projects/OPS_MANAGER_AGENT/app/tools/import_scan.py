from pathlib import Path
import re, json, uuid
from app.core import ROOT, LOGS, now, append_memory, write_memory, log_error
from app.config import is_path_allowed, allowed_paths_text
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus

URL_RE = re.compile(r'https?://[^\s\)\]"\']+')
SERVICE_RE = re.compile(r'(?i)(runpod|porkbun|lemon|paypal|google play|huggingface|github|icedrive|webhook)')
TOKEN_LOOKING_RE = re.compile(r'(?i)(api[_-]?key|secret|token|password|client[_-]?id|webhook|pod[_-]?id|checkout|billing)')


def classify_file(p: Path) -> str:
    name = p.name.lower()
    parts = {part.lower() for part in p.parts}
    if any(part in parts for part in ['node_modules', '.git', '__pycache__', 'build', 'dist', '.venv', 'venv', '.pytest_cache']):
        return 'never touch'
    if name.startswith('.env') or 'secret' in name or name.endswith(('.pem', '.key', '.token')):
        return 'metadata-only tracked'
    if p.suffix.lower() in ['.md', '.txt', '.py', '.js', '.ts', '.tsx', '.jsx', '.kt', '.java', '.xml', '.json', '.yaml', '.yml', '.toml', '.ini', '.gradle']:
        return 'full-text indexed'
    if p.suffix.lower() in ['.log']:
        return 'summary-only indexed'
    try:
        if p.stat().st_size > 5_000_000:
            return 'metadata-only tracked'
    except Exception:
        return 'tracked but not embedded'
    return 'tracked but not embedded'


def scan_project_for_assets(path: str) -> ToolResult:
    base = Path(path).expanduser().resolve()
    if not base.exists():
        return ToolResult(status=ToolResultStatus.FAILED, operation='scan_project_for_assets', component='import_scan', message='Path does not exist.', failed=[path], next_safe_step='Check the path and try again.')
    if not is_path_allowed(base):
        return ToolResult(
            status=ToolResultStatus.BLOCKED,
            operation='scan_project_for_assets',
            component='import_scan',
            message='Import scan blocked because the path is outside configured allowed_paths.',
            not_attempted=[str(base)],
            evidence_paths=[str(ROOT / 'config/allowed_paths.yaml')],
            next_safe_step=f'Add this path to config/allowed_paths.yaml if it should be managed. Current allowed paths:\n{allowed_paths_text()}',
        )

    items: list[dict] = []
    urls: list[dict] = []
    unknown: list[str] = []
    errors: list[dict] = []

    for p in base.rglob('*'):
        if len(items) > 5000:
            break
        try:
            if p.is_dir() and p.name in {'.git', 'node_modules', 'build', 'dist', '.venv', 'venv', '__pycache__', '.pytest_cache'}:
                continue
            if p.is_file():
                cls = classify_file(p)
                rel = str(p)
                size = p.stat().st_size
                items.append({'path': rel, 'classification': cls, 'size': size})
                if cls in ['full-text indexed', 'summary-only indexed'] and size < 1_000_000:
                    txt = p.read_text(encoding='utf-8', errors='ignore')
                    urls.extend([{'url': u, 'source': rel} for u in URL_RE.findall(txt)[:20]])
                    if SERVICE_RE.search(txt) or SERVICE_RE.search(p.name) or TOKEN_LOOKING_RE.search(txt[:4000]):
                        unknown.append(rel)
        except Exception as exc:
            errors.append({'path': str(p), 'error': str(exc)})

    ts = now()
    scan_id = uuid.uuid4().hex[:12]
    (LOGS / 'import_scans').mkdir(parents=True, exist_ok=True)
    evidence_file = LOGS / 'import_scans' / f'{ts.replace(":","-")}_{scan_id}.json'
    evidence_file.write_text(json.dumps({'path': str(base), 'items': items, 'urls': urls, 'unknown': unknown, 'errors': errors}, indent=2), encoding='utf-8')

    md = ['# PROJECT_INDEX', '', f'Last updated: {ts}', '', '## Imported / Scanned Project', '', f'Project path: {base}', f'Scan evidence: {evidence_file}', '', '## File classification sample', '', '| Path | Classification | Size |', '|---|---|---:|']
    for it in items[:800]:
        md.append(f'| {it["path"]} | {it["classification"]} | {it["size"]} |')
    write_memory('PROJECT_INDEX.md', '\n'.join(md) + '\n')

    if urls:
        append_memory('OPERATIONAL_ASSETS.md', '\n## URLs found by import scan ' + ts + '\n\n' + '\n'.join(f'- {u["url"]} — Source: {u["source"]}' for u in urls[:250]) + '\n')

    if unknown or errors:
        append_memory('UNKNOWN_ITEMS.md', '\n## Unknown/service-looking items ' + ts + '\n\n' + '\n'.join(f'- [ ] {x}' for x in unknown[:250]) + ('\n\n### Scan errors\n' + '\n'.join(f'- {e["path"]}: {e["error"]}' for e in errors[:50]) if errors else '') + f'\n\nEvidence: {evidence_file}\n')

    append_memory('LAST_ACTION_LOG.md', f'\n## {ts} SUCCESS\n\nScanned project path {base}. Items: {len(items)} URLs: {len(urls)} unknown/service-looking: {len(unknown)} errors: {len(errors)}. Evidence: {evidence_file}')
    return ToolResult(
        status=ToolResultStatus.SUCCESS if not errors else ToolResultStatus.WARNING,
        operation='scan_project_for_assets',
        component='import_scan',
        message=f'Scanned {len(items)} files without modifying project. Errors: {len(errors)}.',
        succeeded=[str(base)],
        failed=[e['path'] for e in errors[:20]],
        evidence_paths=[str(ROOT / 'memory/PROJECT_INDEX.md'), str(ROOT / 'memory/OPERATIONAL_ASSETS.md'), str(ROOT / 'memory/UNKNOWN_ITEMS.md'), str(evidence_file)],
        data={'items_count': len(items), 'urls_count': len(urls), 'unknown_count': len(unknown), 'errors_count': len(errors)},
        next_safe_step='Review PROJECT_INDEX.md, UNKNOWN_ITEMS.md, and OPERATIONAL_ASSETS.md; confirm what is real/current.',
    )
