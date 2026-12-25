#!/usr/bin/env python3
from __future__ import annotations
import subprocess, sys
from common import ROOT
CMDS=[
 [sys.executable,'tools/scaffold/src/unbounded_tree_self_test.py'],
 [sys.executable,'tools/scaffold/src/doctor.py'],
 [sys.executable,'tools/scaffold/src/russian_doll_core.py','verify','--root','.'],
 [sys.executable,'tools/scaffold/src/scaffold_audit.py'],
 [sys.executable,'tools/scaffold/src/temporal_audit.py'],
 [sys.executable,'tools/scaffold/src/semantic_navigation.py'],
 [sys.executable,'tools/scaffold/src/documentation_audit.py'],
 [sys.executable,'tools/scaffold/src/todo_audit.py'],
 [sys.executable,'tools/scaffold/src/release_blocker_audit.py'],
 [sys.executable,'tools/scaffold/src/document_registry.py'],
 [sys.executable,'tools/scaffold/src/handoff_compiler.py'],
 [sys.executable,'tools/scaffold/src/current_truth.py'],
 [sys.executable,'tools/scaffold/src/context_packet.py','dungeon','generation','solvability'],
]
if __name__=='__main__':
    failed=[]
    for cmd in CMDS:
        print('\n$', ' '.join(cmd))
        rc=subprocess.call(cmd,cwd=ROOT)
        if rc: failed.append((' '.join(cmd),rc))
    print('\nSELF TEST:', 'PASS' if not failed else 'FAIL')
    for x in failed: print(x)
    raise SystemExit(0 if not failed else 1)
