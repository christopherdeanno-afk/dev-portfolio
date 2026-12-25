#!/usr/bin/env python3
from __future__ import annotations
import argparse, fnmatch
from common import ROOT, PC, REPORTS, load_json, write_json, sha256
EXCLUDE=['project_control/BASELINE_FILE_MANIFEST.json','project_control/CURRENT_TRUTH.*','generated/reports/*','PROPAGATION_MANIFEST.md','START_HERE.md','FILE_TREE.md','FILE_TREE.txt','BREADCRUMB.md','TODO_FINISH_ME.md','WORKFLOW.md','CHECKLIST.md','EVIDENCE_LOG.md','HANDOFF.md','REQUIREMENTS.md','IMPLEMENTATION_PLAN.md','QA_TEST_PLAN.md','RELEASE_GATE.md','INCIDENT_AND_ESCALATION.md','DESIGN_TO_DOC_ALIGNMENT.md','MASTER_INDEX.md','STATUS_DASHBOARD.md','*/START_HERE.md','*/FILE_TREE.md','*/FILE_TREE.txt','*/BREADCRUMB.md','*/TODO_FINISH_ME.md','*/WORKFLOW.md','*/CHECKLIST.md','*/EVIDENCE_LOG.md','*/HANDOFF.md','*/REQUIREMENTS.md','*/IMPLEMENTATION_PLAN.md','*/QA_TEST_PLAN.md','*/RELEASE_GATE.md','*/INCIDENT_AND_ESCALATION.md','*/DESIGN_TO_DOC_ALIGNMENT.md','*/MASTER_INDEX.md','*/STATUS_DASHBOARD.md']

def excluded(rel): return any(fnmatch.fnmatch(rel,p) for p in EXCLUDE)
def snapshot():
    d={}
    for p in ROOT.rglob('*'):
        if p.is_file():
            rel=p.relative_to(ROOT).as_posix()
            if '__pycache__' in rel or excluded(rel): continue
            d[rel]=sha256(p)
    return d

def freeze():
    data={'schema_version':1,'files':snapshot()}; write_json(PC/'BASELINE_FILE_MANIFEST.json',data); return len(data['files'])
def impact():
    base=load_json(PC/'BASELINE_FILE_MANIFEST.json').get('files',{}); cur=snapshot()
    changed=sorted(k for k in set(base)|set(cur) if base.get(k)!=cur.get(k))
    claims=load_json(PC/'CLAIM_REGISTRY.json').get('claims',[])
    lines=['# Change Impact Report','',f'Changed/new/removed tracked files: **{len(changed)}**','']
    for rel in changed:
        top=rel.split('/',1)[0]
        lines.append(f'## `{rel}`')
        lines.append(f'- Architectural top-level owner: `{top}`')
        affected=[c for c in claims if c.get('source')==rel or str(c.get('source','')).startswith(top+'/')]
        if affected: lines.append('- Claims to review: '+', '.join(f'`{c["claim_id"]}`' for c in affected))
        lines.append('- Reconcile local owner docs, tests/evidence, TODO/HANDOFF, and current truth if semantics changed.')
        lines.append('')
    out=REPORTS/'CHANGE_IMPACT.md'; out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return out,changed
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--freeze',action='store_true'); args=ap.parse_args()
    if args.freeze: print('Frozen tracked files:',freeze())
    else:
        out,ch=impact(); print('Changed tracked files:',len(ch)); print('Report:',out.relative_to(ROOT))
