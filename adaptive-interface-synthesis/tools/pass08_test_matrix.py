#!/usr/bin/env python3
"""Run or aggregate isolated PASS 01-08 regression batch receipts."""
from __future__ import annotations
import argparse, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'23_EVIDENCE_AND_AUDIT/audit_reports/PASS_08_TEST_MATRIX.json'
RECEIPTS=ROOT/'23_EVIDENCE_AND_AUDIT/audit_reports/pass08_test_batches'
BATCHES=[
 ('pass01_vertical_slice','26_TESTS.test_pass01_vertical_slice',16),
 ('pass02_deepened_slice','26_TESTS.test_pass02_deepened_slice',18),
 ('pass03_multi_operator_supervision','26_TESTS.test_pass03_multi_operator_supervision',14),
 ('pass04_evolutionary_rule_engine','26_TESTS.test_pass04_evolutionary_rule_engine',15),
 ('pass05_compositional_expansion','26_TESTS.test_pass05_compositional_expansion',19),
 ('pass06_real_project_ingestion','26_TESTS.test_pass06_real_project_ingestion',22),
 ('pass07_operational_hardening','26_TESTS.test_pass07_operational_hardening',23),
 ('pass08_external_corpus_expansion','26_TESTS.test_pass08_external_corpus_expansion',20),
]
EXPECTED_TOTAL=sum(x[2] for x in BATCHES)
RECOVERY_DOC_NAMES={"START_HERE.md","BREADCRUMB.md","TODO_FINISH_ME.md","README.md","WORKFLOW.md","CHECKLIST.md","EVIDENCE_LOG.md","CHANGELOG.md","HANDOFF.md","REQUIREMENTS.md","IMPLEMENTATION_PLAN.md","QA_TEST_PLAN.md","RELEASE_GATE.md","INCIDENT_AND_ESCALATION.md","DESIGN_TO_DOC_ALIGNMENT.md","MASTER_INDEX.md","STATUS_DASHBOARD.md","FILE_TREE.md","FILE_TREE.txt","PROPAGATION_MANIFEST.md"}

def sha256(path:Path)->str:
 h=hashlib.sha256();
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()

def tracked_hashes()->dict[str,str]:
 paths=[ROOT/'pyproject.toml',ROOT/'VERSION']
 paths+=sorted((ROOT/'src/adaptive_interface_synthesis').glob('*.py'))
 paths+=sorted((ROOT/'26_TESTS').glob('test_*.py'))
 paths+=sorted(p for p in (ROOT/'26_TESTS/fixtures').rglob('*') if p.is_file() and p.name not in RECOVERY_DOC_NAMES)
 paths+=sorted(p for p in (ROOT/'27_FIXTURE_PROGRAMS/pass06_real_projects').rglob('*') if p.is_file() and p.name not in RECOVERY_DOC_NAMES)
 paths += [ROOT/'tools/pass08_external_corpus.py',ROOT/'tools/pass08_external_campaign.py',ROOT/'tools/pass08_test_matrix.py']
 return {str(p.relative_to(ROOT)):sha256(p) for p in paths}

def snapshot_digest(values:dict[str,str])->str:
 h=hashlib.sha256()
 for name,digest in sorted(values.items()):h.update(name.encode());h.update(b'\0');h.update(digest.encode());h.update(b'\0')
 return h.hexdigest()

def run_batch(label:str)->int:
 matches=[row for row in BATCHES if row[0]==label]
 if len(matches)!=1:
  print(f'unknown batch: {label}',file=sys.stderr);return 2
 label,module,expected=matches[0]
 env=os.environ.copy();env.update({'PYTHONPATH':'src','PYTHONDONTWRITEBYTECODE':'1'})
 with tempfile.TemporaryFile(mode='w+',encoding='utf-8') as out,tempfile.TemporaryFile(mode='w+',encoding='utf-8') as err:
  completed=subprocess.run([sys.executable,'-m','unittest',module,'-q'],cwd=ROOT,env=env,text=True,stdout=out,stderr=err,check=False,timeout=1200)
  out.seek(0);err.seek(0);combined=out.read()+'\n'+err.read()
 counts=re.findall(r'Ran\s+(\d+)\s+tests?',combined);observed=int(counts[-1]) if counts else 0
 hashes=tracked_hashes();passed=completed.returncode==0 and observed==expected
 receipt={'schema_version':1,'pass_id':'PASS_08_EXTERNAL_CORPUS_EXPANSION','label':label,'module':module,'expected_tests':expected,'observed_tests':observed,'status':'PASS' if passed else 'FAIL','tracked_input_digest':snapshot_digest(hashes),'tracked_input_sha256':hashes,'diagnostic_tail':'' if passed else combined[-12000:]}
 RECEIPTS.mkdir(parents=True,exist_ok=True);(RECEIPTS/f'{label}.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
 print(f'{label}: {receipt["status"]} ({observed}/{expected})')
 return 0 if passed else 1

def aggregate()->int:
 failures=[];rows=[]
 for label,module,expected in BATCHES:
  path=RECEIPTS/f'{label}.json'
  if not path.is_file():failures.append(f'missing receipt: {label}');continue
  row=json.loads(path.read_text());rows.append(row)
  if row.get('status')!='PASS' or row.get('observed_tests')!=expected or row.get('module')!=module:failures.append(f'invalid receipt: {label}')
 current=tracked_hashes();digest=snapshot_digest(current)
 for row in rows:
  if row.get('tracked_input_digest')!=digest or row.get('tracked_input_sha256')!=current:failures.append(f'tracked inputs differ for {row.get("label")}')
 observed=sum(int(row.get('observed_tests',0)) for row in rows if row.get('status')=='PASS')
 status='PASS' if not failures and observed==EXPECTED_TOTAL and len(rows)==len(BATCHES) else 'FAIL'
 report={'schema_version':8,'pass_id':'PASS_08_EXTERNAL_CORPUS_EXPANSION','status':status,'expected_total':EXPECTED_TOTAL,'observed_total':observed,'batches':rows,'process_isolation':{'enabled':True,'process_count':len(rows),'mode':'independent top-level batch receipts then immutable aggregation','reason':'Prevents cross-generation process, generated-adapter, and campaign-state contamination.'},'tracked_input_digest':digest,'tracked_input_sha256':current,'truth_boundary':'147 tests cover retained PASS 01-08 behavior only; no general project support, dependency solving, sandbox, visual GUI, cross-platform, or release claim.','failures':failures}
 REPORT.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(f'PASS 08 TEST MATRIX: {status} ({observed}/{EXPECTED_TOTAL})')
 for failure in failures:print('-',failure)
 return 0 if status=='PASS' else 1

def verify()->int:
 try:r=json.loads(REPORT.read_text())
 except Exception as e:print('PASS 08 TEST MATRIX REPORT: FAIL',e);return 1
 failures=[]
 if r.get('status')!='PASS' or r.get('observed_total')!=EXPECTED_TOTAL:failures.append('retained report is not 147/147 PASS')
 current=tracked_hashes()
 if r.get('tracked_input_sha256')!=current:failures.append('tracked source/test hashes changed')
 print('PASS 08 TEST MATRIX REPORT:', 'PASS' if not failures else 'FAIL')
 for f in failures:print('-',f)
 return 0 if not failures else 1

def main()->int:
 ap=argparse.ArgumentParser();ap.add_argument('--batch',choices=[x[0] for x in BATCHES]);ap.add_argument('--aggregate',action='store_true');ap.add_argument('--verify-report',action='store_true');a=ap.parse_args()
 if a.batch:return run_batch(a.batch)
 if a.aggregate:return aggregate()
 if a.verify_report:return verify()
 ap.error('choose --batch, --aggregate, or --verify-report')
if __name__=='__main__':raise SystemExit(main())
