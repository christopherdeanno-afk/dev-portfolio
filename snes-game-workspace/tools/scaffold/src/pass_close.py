#!/usr/bin/env python3
from __future__ import annotations
import subprocess, sys, datetime as dt
from common import ROOT, PC, REPORTS, current_pass, load_json, write_json
from current_truth import compile_truth

def run(args):
    p=subprocess.run(args,cwd=ROOT,text=True,capture_output=True)
    return p.returncode,p.stdout+p.stderr
if __name__=='__main__':
    pno=current_pass(); checks=[]
    commands=[
        [sys.executable,'tools/scaffold/src/russian_doll_core.py','refresh','--root','.'],
        [sys.executable,'tools/scaffold/src/russian_doll_core.py','verify','--root','.'],
        [sys.executable,'tools/scaffold/src/scaffold_audit.py'],
        [sys.executable,'tools/scaffold/src/temporal_audit.py'],
        [sys.executable,'tools/scaffold/src/semantic_navigation.py'],
        [sys.executable,'tools/scaffold/src/documentation_audit.py'],
        [sys.executable,'tools/scaffold/src/todo_audit.py'],
        [sys.executable,'tools/scaffold/src/release_blocker_audit.py'],
    ]
    for cmd in commands:
        rc,out=run(cmd); checks.append({'command':' '.join(cmd),'returncode':rc,'output':out[-8000:]})
    truth,truth_issues=compile_truth(); ok=all(x['returncode']==0 for x in checks) and not truth_issues
    report=['# Pass Closure Report','',f'Pass: **{pno}**',f'Result: **{"PASS" if ok else "BLOCKED"}**','', '## Checks','']
    for x in checks: report += [f'### `{x["command"]}`',f'Return code: `{x["returncode"]}`','```text',x['output'].rstrip(),'```','']
    outp=REPORTS/f'PASS_{pno:03d}_CLOSURE.md'; outp.write_text('\n'.join(report)+'\n',encoding='utf-8')
    cp=PC/'CURRENT_PASS.json'
    if cp.exists():
        data=load_json(cp); data['status']='closed' if ok else 'blocked'; data['closed_utc']=dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(); write_json(cp,data)
    print('Closure:', 'PASS' if ok else 'BLOCKED'); print('Report:',outp.relative_to(ROOT)); raise SystemExit(0 if ok else 1)
