#!/usr/bin/env python3
from __future__ import annotations
import argparse
from common import ROOT, PC, load_json, write_json

DEFAULT_IGNORE = {
    '.git', '.venv', '__pycache__', '.pytest_cache', '.mypy_cache',
    '.ruff_cache', 'target',
}


def ignored_directory_names() -> set[str]:
    """Use the canonical Russian Doll tree exclusion policy for topology audit."""
    config = load_json(ROOT / 'russian_doll_config.json')
    configured = config.get('tree', {}).get('ignore_names', [])
    if not isinstance(configured, list) or not all(isinstance(name, str) for name in configured):
        raise ValueError('tree.ignore_names must be an array of strings')
    return DEFAULT_IGNORE | set(configured)

def current_dirs():
    ignored = ignored_directory_names()
    out=['.']
    for p in ROOT.rglob('*'):
        if p.is_dir() and not any(x in ignored for x in p.relative_to(ROOT).parts):
            out.append(p.relative_to(ROOT).as_posix())
    return sorted(set(out))

def freeze():
    data={'schema_version':1,'source':'current physical workspace after bootstrap','managed_folders':current_dirs()}
    write_json(PC/'SCAFFOLD_BASELINE.json',data)
    return data

def audit():
    base=load_json(PC/'SCAFFOLD_BASELINE.json')
    old=set(base.get('managed_folders',[])); cur=set(current_dirs())
    add=sorted(cur-old); rem=sorted(old-cur)
    changes={}
    p=PC/'TOPOLOGY_CHANGE_REGISTER.json'
    if p.exists(): changes=load_json(p)
    approved={x.get('path') for x in changes.get('changes',[]) if x.get('approved') is True}
    unapproved=[x for x in add if x not in approved]
    issues=[f'unapproved new managed folder: {x}' for x in unapproved]
    issues += [f'baseline managed folder missing: {x}' for x in rem]
    return issues, {'baseline':len(old),'current':len(cur),'added':add,'removed':rem}

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--freeze',action='store_true'); args=ap.parse_args()
    if args.freeze:
        d=freeze(); print(f'Frozen scaffold baseline: {len(d["managed_folders"])} folders'); raise SystemExit(0)
    issues,stats=audit(); print('SCAFFOLD AUDIT'); print('==============')
    print(f'Baseline: {stats["baseline"]} Current: {stats["current"]} Added: {len(stats["added"])} Removed: {len(stats["removed"])}')
    for i in issues: print('ERROR:',i)
    print('RESULT:', 'PASS' if not issues else 'FAIL')
    raise SystemExit(0 if not issues else 1)
