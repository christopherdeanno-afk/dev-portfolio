#!/usr/bin/env python3
from __future__ import annotations
from common import ROOT, PC, load_json


def audit():
    claims=list(load_json(PC/'CLAIM_REGISTRY.json').get('claims',[]))
    edges=list(load_json(PC/'SUPERSESSION_REGISTRY.json').get('edges',[]))
    issues=[]
    ids={}
    for c in claims:
        cid=c.get('claim_id')
        if not cid: issues.append('claim missing claim_id'); continue
        if cid in ids: issues.append(f'duplicate claim_id: {cid}')
        ids[cid]=c
        for f in ('subject','text','temporal_state','authority','effective_pass','source'):
            if f not in c: issues.append(f'{cid}: missing {f}')
        src=c.get('source')
        if src and not (ROOT/src).exists(): issues.append(f'{cid}: missing source path {src}')
        if c.get('temporal_state') not in {'current','historical','superseded','planned','rejected'}:
            issues.append(f'{cid}: invalid temporal_state {c.get("temporal_state")!r}')
    for e in edges:
        old=e.get('superseded_claim'); new=e.get('superseding_claim')
        if old not in ids: issues.append(f'supersession edge missing old claim: {old}')
        if new not in ids: issues.append(f'supersession edge missing new claim: {new}')
        if old in ids and ids[old].get('temporal_state') == 'current':
            issues.append(f'superseded claim still marked current: {old}')
    return issues, {'claims':len(claims),'supersession_edges':len(edges),'issues':len(issues)}

if __name__=='__main__':
    issues,stats=audit()
    print('TEMPORAL AUDIT')
    print('==============')
    for k,v in stats.items(): print(f'{k}: {v}')
    for i in issues: print('ERROR:',i)
    print('RESULT:', 'PASS' if not issues else 'FAIL')
    raise SystemExit(0 if not issues else 1)
