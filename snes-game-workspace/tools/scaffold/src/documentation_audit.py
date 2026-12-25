#!/usr/bin/env python3
from __future__ import annotations
import importlib.util
from common import ROOT, PC, load_json

CORE_PATH=ROOT/'tools'/'scaffold'/'src'/'russian_doll_core.py'
spec=importlib.util.spec_from_file_location('rdcore',CORE_PATH)
rd=importlib.util.module_from_spec(spec); spec.loader.exec_module(rd)

def audit():
    cfg=rd.normalize_config(ROOT,rd.load_config(ROOT))
    issues=[]
    for e in cfg['managed_folders']:
        folder=rd.resolve_managed_folder(ROOT,e['path'])
        for name in rd.CLASS_DOCS[e['class']]:
            if not (folder/name).is_file(): issues.append(f'{e["path"]}: missing {name}')
    for p in ['project_control/CURRENT_TRUTH.md','project_control/CLAIM_REGISTRY.json','project_control/SEMANTIC_ROUTES.json','project_control/MASTER_FILE_TREE_SOURCE.txt','SCAFFOLDING_CONTRACT.md']:
        if not (ROOT/p).exists(): issues.append(f'missing control document: {p}')
    return issues, len(cfg['managed_folders'])

if __name__=='__main__':
    issues,count=audit(); print('DOCUMENTATION AUDIT'); print('==================='); print('Managed folders:',count,'Issues:',len(issues))
    for i in issues: print('ERROR:',i)
    print('RESULT:', 'PASS' if not issues else 'FAIL')
    raise SystemExit(0 if not issues else 1)
