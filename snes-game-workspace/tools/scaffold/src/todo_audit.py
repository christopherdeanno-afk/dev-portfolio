#!/usr/bin/env python3
from __future__ import annotations
from common import ROOT, PC, load_json
VALID={'open','blocked','resolved','rejected','superseded'}
def audit():
    items=load_json(PC/'TODO_REGISTRY.json').get('todos',[]); issues=[]; seen=set()
    for x in items:
        tid=x.get('todo_id')
        if not tid or tid in seen: issues.append(f'invalid/duplicate todo_id: {tid!r}')
        seen.add(tid)
        if x.get('status') not in VALID: issues.append(f'{tid}: invalid status {x.get("status")!r}')
        src=x.get('source')
        if src and not (ROOT/src).exists(): issues.append(f'{tid}: missing source {src}')
        if x.get('status')=='resolved' and 'resolved_pass' not in x: issues.append(f'{tid}: resolved without resolved_pass')
    return issues,len(items)
if __name__=='__main__':
    issues,count=audit(); print('TODO LIFECYCLE AUDIT'); print('Items:',count,'Issues:',len(issues)); [print('ERROR:',i) for i in issues]; print('RESULT:','PASS' if not issues else 'FAIL'); raise SystemExit(0 if not issues else 1)
