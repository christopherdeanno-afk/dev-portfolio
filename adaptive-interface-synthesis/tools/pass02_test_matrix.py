#!/usr/bin/env python3
"""Run the retained PASS 01 + PASS 02 test matrix in bounded subprocess batches."""
from __future__ import annotations
import argparse, json, os, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PASS02='26_TESTS.test_pass02_deepened_slice.Pass02DeepenedSliceTests'
BATCHES=[
 ('pass01_regression',['26_TESTS/test_pass01_vertical_slice.py'],16),
 ('pass02_model_and_fail_closed',[f'{PASS02}.{n}' for n in [
  'test_discovers_argument_sections_and_nested_mutex','test_gui_contract_covers_sections_and_relationships',
  'test_required_mutex_rejects_zero_active_members','test_required_mutex_rejects_two_active_members',
  'test_optional_defaults_are_not_reemitted','test_nondefault_values_and_fixed_nargs_serialize',
  'test_gui_contract_mismatch_fails_validation','test_relationship_reference_corruption_fails_model_validation',
  'test_visual_gui_truth_remains_unverified','test_unassigned_group_chain_fails_closed',
  'test_nested_mutex_inside_mutex_fails_closed','test_custom_action_fails_closed',
  'test_dynamic_group_title_fails_closed','test_mutation_campaign_requires_values']],14),
 ('pass02_mutation_and_privacy',[f'{PASS02}.{n}' for n in [
  'test_grouped_pipeline_executes_and_records_repair_campaign','test_customer_zip_omits_raw_mutation_history']],2),
 ('pass02_reproducibility',[f'{PASS02}.{n}' for n in [
  'test_package_build_is_byte_reproducible','test_manifest_declares_reproducibility']],2),
]
def main()->int:
 ap=argparse.ArgumentParser(); ap.add_argument('--report'); args=ap.parse_args()
 env=dict(os.environ); env['PYTHONPATH']='src'; env['PYTHONDONTWRITEBYTECODE']='1'
 rows=[]; total=0; failures=[]
 for label,targets,expected in BATCHES:
  cp=subprocess.run([sys.executable,'-m','unittest','-v',*targets],cwd=ROOT,env=env,text=True,capture_output=True)
  merged=cp.stdout+'\n'+cp.stderr
  m=re.search(r'Ran (\d+) tests?',merged); observed=int(m.group(1)) if m else None
  ok=cp.returncode==0 and observed==expected
  if not ok: failures.append(label)
  total += observed or 0
  rows.append({'label':label,'expected_tests':expected,'observed_tests':observed,'returncode':cp.returncode,'status':'PASS' if ok else 'FAIL'})
 report={'schema_version':1,'status':'PASS' if not failures and total==34 else 'FAIL','expected_total':34,'observed_total':total,'failures':failures,'batches':rows,'truth_boundary':'34 retained tests cover PASS 01 regression and the bounded PASS 02 relationship, mutation/privacy, and reproducibility scope only.'}
 if args.report:
  p=ROOT/args.report; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(f"PASS 02 TEST MATRIX: {report['status']} ({total}/34)")
 for r in rows: print(f"- {r['label']}: {r['status']} ({r['observed_tests']}/{r['expected_tests']})")
 return 0 if report['status']=='PASS' else 1
if __name__=='__main__': raise SystemExit(main())
