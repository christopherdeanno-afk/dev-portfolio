#!/usr/bin/env python3
"""Rebuild the bootstrap scaffold from the retained structured master tree.

This is a scaffold compiler, not a product backup. It recreates the tree-defined
bootstrap files plus Russian Doll infrastructure. Product implementation added in
later passes should be preserved through normal version control/archive workflows.
"""
from __future__ import annotations
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parents[3]
TREE_SOURCE = SOURCE_ROOT / 'project_control' / 'MASTER_FILE_TREE_SOURCE.txt'


def parse_tree(text: str):
    entries=[]; stack=[]
    for idx,line in enumerate(text.splitlines(),1):
        if idx==1:
            if not line.endswith('/'): raise ValueError('master tree root line must end in /')
            root=line.rstrip('/'); entries.append((0,root,True,Path(root))); stack=[root]; continue
        if not line.strip(): continue
        m=re.match(r'^((?:│   |    )*)(?:├── |└── )(.*)$',line)
        if not m: raise ValueError(f'unparsed tree line {idx}: {line!r}')
        prefix,name=m.groups(); depth=len(prefix)//4+1; is_dir=name.endswith('/'); clean=name[:-1] if is_dir else name
        stack=stack[:depth]; path=Path(*stack,clean); entries.append((depth,clean,is_dir,path))
        if is_dir: stack.append(clean)
    return entries


def run(cmd, cwd):
    p=subprocess.run(cmd,cwd=cwd,text=True)
    if p.returncode: raise SystemExit(p.returncode)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--destination',type=Path,required=True,help='Directory that will contain rebuilt project_root/')
    ap.add_argument('--force',action='store_true',help='Delete destination first if it exists')
    ap.add_argument('--verify',action='store_true',help='Run the full Russian Doll self-test after generation')
    args=ap.parse_args()
    dest_base=args.destination.resolve(); dest_root=dest_base/'project_root'
    if dest_base.exists():
        if not args.force and any(dest_base.iterdir()): raise SystemExit(f'Destination not empty: {dest_base}')
        if args.force: shutil.rmtree(dest_base)
    dest_root.mkdir(parents=True,exist_ok=True)

    text=TREE_SOURCE.read_text(encoding='utf-8'); entries=parse_tree(text)
    # Recreate exact tree-defined topology and copy the current bootstrap version of each explicit file.
    for depth,name,is_dir,full in entries:
        if depth==0: continue
        rel=full.relative_to('project_root'); target=dest_root/rel
        if is_dir: target.mkdir(parents=True,exist_ok=True)
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            src=SOURCE_ROOT/rel
            if not src.is_file(): raise SystemExit(f'Bootstrap source file missing: {rel}')
            shutil.copy2(src,target)

    # Install the Russian Doll toolset and control-plane extras that intentionally sit beside the supplied tree.
    # Install Russian Doll files into owners already present in the master scaffold.
    for rel in [
      'tools/scaffold/src/common.py','tools/scaffold/src/current_truth.py','tools/scaffold/src/temporal_audit.py',
      'tools/scaffold/src/semantic_navigation.py','tools/scaffold/src/scaffold_audit.py','tools/scaffold/src/documentation_audit.py',
      'tools/scaffold/src/context_packet.py','tools/scaffold/src/change_impact.py','tools/scaffold/src/doctor.py',
      'tools/scaffold/src/pass_init.py','tools/scaffold/src/pass_close.py','tools/scaffold/src/self_test.py','tools/scaffold/src/unbounded_tree_self_test.py','tools/scaffold/src/russian_doll_core.py',
      'tools/scaffold/src/document_registry.py','tools/scaffold/src/todo_audit.py','tools/scaffold/src/release_blocker_audit.py','tools/scaffold/src/handoff_compiler.py',
      'tools/scaffold/config/TREE_PRIMACY_CONTRACT.md','tools/scaffold/config/TEMPORAL_TRUTH_CONTRACT.md','tools/scaffold/config/DOCUMENT_CONTRACTS.md',
      'tools/workspace_bootstrap/src/bootstrap_from_master_tree.py'
    ]:
        src=SOURCE_ROOT/rel; dst=dest_root/rel; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
    extras=[
      'russian_doll_config.json',
      'project_control/MASTER_FILE_TREE_SOURCE.txt',
      'project_control/BOOTSTRAP_PROJECT_BRIEF.md',
      'project_control/BOOTSTRAP_SOURCE_STATS.json',
      'project_control/TREE_PRIMACY_CONTRACT.md',
      'project_control/OWNERSHIP_REGISTRY.json',
      'project_control/CLAIM_REGISTRY.json',
      'project_control/SUPERSESSION_REGISTRY.json',
      'project_control/SEMANTIC_ROUTES.json',
      'project_control/AUTHORITY_REGISTRY.json',
      'project_control/TODO_REGISTRY.json',
      'project_control/RELEASE_BLOCKER_REGISTRY.json',
      'project_control/DOCUMENT_REGISTRY.json',
      'project_control/DOCUMENT_LIFECYCLE.md',
      'project_control/TOPOLOGY_DELTA.json',
      'project_control/TOPOLOGY_CHANGE_REGISTER.json',
    ]
    for rel in extras:
        src=SOURCE_ROOT/rel
        if src.exists():
            (dest_root/rel).parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dest_root/rel)

    py=sys.executable
    # Create V5 generated/control outputs before the single scaffold pass so the
    # navigation digest is born current rather than immediately becoming stale.
    run([py,'tools/scaffold/src/current_truth.py'],dest_root)
    run([py,'tools/scaffold/src/handoff_compiler.py'],dest_root)
    # Materialize the default successor-context report before navigation is
    # generated, so a later self-test updates an existing file rather than
    # introducing a new path after FILE_TREE/START_HERE were compiled.
    run([py,'tools/scaffold/src/context_packet.py','dungeon','generation','solvability'],dest_root)
    run([py,'tools/scaffold/src/scaffold_audit.py','--freeze'],dest_root)
    run([py,'tools/scaffold/src/change_impact.py','--freeze'],dest_root)
    run([py,'tools/scaffold/src/russian_doll_core.py','scaffold','--root','.'],dest_root)
    run([py,'tools/scaffold/src/document_registry.py'],dest_root)
    if args.verify:
        run([py,'tools/scaffold/src/self_test.py'],dest_root)
    else:
        run([py,'tools/scaffold/src/russian_doll_core.py','verify','--root','.'],dest_root)
    print(f'REBUILD COMPLETE: {dest_root}')

if __name__=='__main__':
    main()
