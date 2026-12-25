#!/usr/bin/env python3
from __future__ import annotations
import hashlib
from common import ROOT, PC, write_json

def classify(rel: str, name: str):
    generated = name in {'START_HERE.md','FILE_TREE.md'} or rel.startswith('generated/reports/') or rel == 'project_control/CURRENT_TRUTH.md'
    historical = rel.startswith('archive/') or '/archive/' in rel or name in {'CHANGELOG.md','EVIDENCE_LOG.md'}
    current_control = rel.startswith('project_control/') or rel in {'README.md','PROJECT_CHARTER.md','GAME_DESIGN_BIBLE.md','TECHNICAL_VISION.md','SCAFFOLDING_CONTRACT.md','ARCHITECTURE_MAP.md','IMPLEMENTATION_ORDER.md','DEPENDENCY_MAP.md','HANDOFF.md','STATUS_DASHBOARD.md'}
    if generated: return 'generated_projection','generated','generated_projection'
    if historical: return 'historical','frozen','historical'
    if current_control: return 'current','hot','local_owner'
    return 'planned_or_owner','warm','local_owner'

def build():
    docs=[]
    for p in sorted(ROOT.rglob('*.md'),key=lambda x:x.as_posix().lower()):
        rel=p.relative_to(ROOT).as_posix(); lifecycle,temp,auth=classify(rel,p.name)
        docs.append({'document_id':'DOC-'+hashlib.sha1(rel.encode()).hexdigest()[:12].upper(),'path':rel,'lifecycle':lifecycle,'temperature':temp,'authority':auth,'generated':lifecycle=='generated_projection','generated_by':'Russian Doll V5' if lifecycle=='generated_projection' else None})
    write_json(PC/'DOCUMENT_REGISTRY.json',{'schema_version':1,'documents':docs})
    return docs
if __name__=='__main__':
    docs=build(); print('Registered Markdown documents:',len(docs))
