#!/usr/bin/env python3
from __future__ import annotations
from common import PC, REPORTS, load_json

def build():
    truth=load_json(PC/'CURRENT_TRUTH.json').get('resolved_claims',[])
    todos=[x for x in load_json(PC/'TODO_REGISTRY.json').get('todos',[]) if x.get('status') in {'open','blocked'}]
    blockers=[x for x in load_json(PC/'RELEASE_BLOCKER_REGISTRY.json').get('blockers',[]) if x.get('status') in {'open','blocked'}]
    lines=['# Generated Current-Only Handoff','', '> Projection only. Human owner docs and registered claims remain authoritative.','', '## Current truth','']
    for c in truth: lines.append(f'- **{c["subject"]}** — {c["text"]}')
    lines += ['','## Open TODOs','']
    for x in todos: lines.append(f'- `{x["todo_id"]}` — {x["title"]} (owner `{x["owner"]}`)')
    lines += ['','## Open release blockers','']
    for x in blockers: lines.append(f'- `{x["blocker_id"]}` — {x["reason"]} (owner `{x["owner"]}`)')
    lines += ['','## Successor protocol','1. Read `project_control/CURRENT_TRUTH.md`.','2. Resolve task via `project_control/SEMANTIC_ROUTES.json` or `context_packet.py`.','3. Enter the owner and read local START_HERE/BREADCRUMB/TODO.','4. Search the existing scaffold before adding topology.','5. Preserve explicit historical evidence; update current owner truth and lifecycle registries at closure.']
    out=REPORTS/'CURRENT_HANDOFF.md'; out.write_text('\n'.join(lines)+'\n',encoding='utf-8'); return out
if __name__=='__main__': print('Wrote',build())
