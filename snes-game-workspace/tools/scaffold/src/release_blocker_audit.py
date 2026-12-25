#!/usr/bin/env python3
from __future__ import annotations
from common import PC, load_json
VALID={'open','blocked','resolved','waived','superseded'}
def audit():
    items=load_json(PC/'RELEASE_BLOCKER_REGISTRY.json').get('blockers',[]); issues=[]; seen=set()
    for x in items:
        bid=x.get('blocker_id')
        if not bid or bid in seen: issues.append(f'invalid/duplicate blocker_id: {bid!r}')
        seen.add(bid)
        if x.get('status') not in VALID: issues.append(f'{bid}: invalid status {x.get("status")!r}')
        if not str(x.get('reason','')).strip(): issues.append(f'{bid}: blank reason')
        if x.get('status')=='resolved' and 'resolved_pass' not in x: issues.append(f'{bid}: resolved without resolved_pass')
    return issues,len(items)
if __name__=='__main__':
    issues,count=audit(); print('RELEASE BLOCKER AUDIT'); print('Items:',count,'Issues:',len(issues)); [print('ERROR:',i) for i in issues]; print('RESULT:','PASS' if not issues else 'FAIL'); raise SystemExit(0 if not issues else 1)
