#!/usr/bin/env python3
from __future__ import annotations
from common import ROOT, PC, load_json
if __name__=='__main__':
    cfg=load_json(ROOT/'russian_doll_config.json')
    claims=load_json(PC/'CLAIM_REGISTRY.json').get('claims',[])
    routes=load_json(PC/'SEMANTIC_ROUTES.json').get('routes',[])
    print('RUSSIAN DOLL V5 DOCTOR')
    print('Root:',ROOT)
    print('Managed folders:',len(cfg.get('managed_folders',[])))
    print('Claims:',len(claims),'current:',sum(c.get('temporal_state')=='current' for c in claims))
    print('Semantic routes:',len(routes))
    print('Tree source:',(PC/'MASTER_FILE_TREE_SOURCE.txt').exists())
    print('Scaffold baseline:',(PC/'SCAFFOLD_BASELINE.json').exists())
    print('Current truth:',(PC/'CURRENT_TRUTH.md').exists())
