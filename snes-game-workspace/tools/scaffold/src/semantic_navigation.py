#!/usr/bin/env python3
from __future__ import annotations
from common import ROOT, PC, load_json


def audit():
    data=load_json(PC/'SEMANTIC_ROUTES.json')
    issues=[]; seen=set()
    for r in data.get('routes',[]):
        rid=r.get('id')
        if not rid or rid in seen: issues.append(f'invalid/duplicate route id: {rid!r}')
        seen.add(rid)
        if not r.get('keywords'): issues.append(f'{rid}: no keywords')
        if not r.get('owners'): issues.append(f'{rid}: no owners')
        for p in r.get('owners',[]):
            if not (ROOT/p).exists(): issues.append(f'{rid}: missing owner path {p}')
    return issues, len(seen)

if __name__=='__main__':
    issues,count=audit()
    print('SEMANTIC NAVIGATION AUDIT')
    print('Routes:',count,'Issues:',len(issues))
    for i in issues: print('ERROR:',i)
    print('RESULT:', 'PASS' if not issues else 'FAIL')
    raise SystemExit(0 if not issues else 1)
