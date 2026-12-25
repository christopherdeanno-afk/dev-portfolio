#!/usr/bin/env python3
from __future__ import annotations
import json, shutil, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'src'
if str(SRC) not in sys.path: sys.path.insert(0,str(SRC))
from adaptive_interface_synthesis.behavioral_discovery import BehavioralBudget, BehavioralDiscoveryProvider, compete_command_grammars, evaluate_behavioral_promotion, reconcile_behavioral_with_static, transactional_commit
from adaptive_interface_synthesis.behavioral_discovery.claims import build_surface_claim
from adaptive_interface_synthesis.behavioral_discovery.verification import run_behavioral_cases
from adaptive_interface_synthesis.project_identification import identify_project
from adaptive_interface_synthesis.project_intake import tree_digest
from adaptive_interface_synthesis.project_discovery import extract_project_argparse
from adaptive_interface_synthesis.util import write_json

CORPUS=ROOT/'29_DATASETS_AND_CORPORA/pass08_external_distributions'
OUT=ROOT/'23_EVIDENCE_AND_AUDIT/audit_reports/pass11_behavioral_promotion'
REG=ROOT/'09_RULE_VALIDATION_AND_SELECTION/verified_rule_store/pass11_behavioral_promotions'
STAGE=ROOT/'23_EVIDENCE_AND_AUDIT/audit_reports/PASS_11_BEHAVIORAL_EVIDENCE_STAGE.json'

def source(label): return CORPUS/label/'payload'
def receipt(label): return json.loads((CORPUS/label/'SOURCE_RECEIPT.json').read_text())
def static_spec(path):
    try:
        i=identify_project(path); return extract_project_argparse(path,i).to_dict()
    except Exception: return None

def build_target(provider,label,negative_cases,holdout_cases,boundary):
    path=source(label); reports=[]
    for i in (1,2):
        print(f'[pass11-evidence] discover {label} repeat {i}',flush=True)
        row=provider.discover(path,run_safe_examples=True); reports.append(row); write_json(OUT/f'{label}_discovery_{i}.json',row)
    print(f'[pass11-evidence] verify negatives/holdouts {label}',flush=True)
    negative=run_behavioral_cases(path,reports[0],negative_cases)
    holdout=run_behavioral_cases(path,reports[0],holdout_cases)
    reconciliation=reconcile_behavioral_with_static(reports[0],static_spec(path))
    meta=receipt(label); dist=meta['distribution']
    claim=build_surface_claim(reports=reports,target_tree_sha256=tree_digest(path)[0],target_name=dist['name'],target_version=dist['version'],negative_probe_count=negative['pass_count'],holdout_execution_count=holdout['pass_count'],reconciliation=reconciliation,support_boundary=boundary).to_dict()
    claim['external_source_receipt_tree_sha256']=meta['tree_sha256']
    decision=evaluate_behavioral_promotion(claim,reconciliation=reconciliation,negative_report=negative,holdout_report=holdout,provider_direct_promotion_authority=False)
    prefix=dist['name'].lower().replace('-','_')
    for suffix,obj in [('claim',claim),('reconciliation',reconciliation),('negative',negative),('holdout',holdout),('promotion',decision)]: write_json(OUT/f'{prefix}_{suffix}.json',obj)
    tx=transactional_commit(REG/f'{prefix}.json',decision); write_json(OUT/f'{prefix}_registry_transaction.json',tx)
    return reports[0],decision,tx

def main():
    for p in (OUT,REG):
        if p.exists(): shutil.rmtree(p)
        p.mkdir(parents=True,exist_ok=True)
    provider=BehavioralDiscoveryProvider(BehavioralBudget(max_probes=50,max_depth=3,timeout_seconds=8.0,allow_safe_examples=True))
    semver_report,semver_decision,semver_tx=build_target(provider,'semver_3_0_4',[
        {'case_id':'compare-missing','kind':'negative','operation_id':'compare','argv_suffix':[],'expected_returncode':'nonzero'},
        {'case_id':'nextver-invalid-choice','kind':'negative','operation_id':'nextver','argv_suffix':['1.2.3','not-a-part'],'expected_returncode':'nonzero'},
        {'case_id':'bump-invalid-version','kind':'negative','operation_id':'bump.major','argv_suffix':['not-a-version'],'expected_returncode':'nonzero'},
    ],[
        {'case_id':'compare-reverse','kind':'holdout','operation_id':'compare','argv_suffix':['2.0.0','1.2.3'],'expected_returncode':0,'expected_stdout':'1'},
        {'case_id':'bump-minor-holdout','kind':'holdout','operation_id':'bump.minor','argv_suffix':['2.3.4'],'expected_returncode':0,'expected_stdout':'2.4.0'},
        {'case_id':'nextver-patch-holdout','kind':'holdout','operation_id':'nextver','argv_suffix':['1.2.3','patch'],'expected_returncode':0,'expected_stdout':'1.2.4'},
    ],['exact unchanged semver 3.0.4 source tree hash','eight behaviorally observed leaf operations through depth two','trusted dependency-ready Linux Python host','no interactive, network, destructive, or plugin-loaded behavior'])
    cairo_report,cairo_decision,cairo_tx=build_target(provider,'cairosvg_2_8_2',[
        {'case_id':'missing-input','kind':'negative','operation_id':'root','argv_suffix':[],'expected_returncode':'nonzero'},
        {'case_id':'invalid-format','kind':'negative','operation_id':'root','argv_suffix':['--format','invalid-format','-'],'expected_returncode':'nonzero'},
    ],[
        {'case_id':'svg-file-output','kind':'holdout','operation_id':'root','argv_suffix':['--format','svg','--output','<output:svg>','<fixture:svg>'],'expected_returncode':0,'expected_created_min':1},
        {'case_id':'png-file-output','kind':'holdout','operation_id':'root','argv_suffix':['--format','png','--output','<output:png>','<fixture:svg>'],'expected_returncode':0,'expected_created_min':1},
    ],['exact unchanged CairoSVG 2.8.2 source tree hash','runtime-help recovered format choices eps/pdf/png/ps/svg','trusted dependency-ready Linux Python host','safe local SVG input and local output paths only','unsafe option is not exercised or promoted'])
    grammar=compete_command_grammars(semver_report); write_json(OUT/'semver_grammar_competition.json',grammar)
    holdouts=[]
    for label in ('idna_3_17','url_normalize_3_0_0'):
        print(f'[pass11-evidence] unseen holdout {label}',flush=True)
        b=provider.discover(source(label),run_safe_examples=True); r=reconcile_behavioral_with_static(b,static_spec(source(label)))
        row={'label':label,'status':r['status'],'behavioral_operation_count':len(b.get('operations',[])),'safe_execution_passes':sum(x.get('status')=='PASS' for x in b.get('safe_executions',[])),'reconciliation':r}; holdouts.append(row); write_json(OUT/f'{label}_behavioral_holdout.json',{'behavioral':b,'reconciliation':r})
    catalog=provider.discover(source('mrcfile_1_5_4'),run_safe_examples=True)
    rejected_claim={'claim_id':'behavioral-claim-mrcfile-catalog','target_tree_sha256':tree_digest(source('mrcfile_1_5_4'))[0],'external_source_receipt_tree_sha256':receipt('mrcfile_1_5_4')['tree_sha256'],'target_name':'mrcfile','target_version':'1.5.4','category':'entry_point_catalog','value':{'entry_point_catalog':catalog.get('entry_point_catalog',[])},'evidence':['distribution_metadata:console_scripts'],'positive_execution_count':0,'negative_probe_count':0,'holdout_execution_count':0,'repeated_discovery_count':1,'deterministic_surface':False,'contradictions':[],'support_boundary':['explicit entry-point selection required'],'confidence':0.2,'lifecycle':'CANDIDATE','evidence_source':'RESTRICTED_BEHAVIORAL_SUPPORT'}
    rejected=evaluate_behavioral_promotion(rejected_claim,reconciliation={'status':'INSUFFICIENT_EVIDENCE','disagreements':[]},negative_report={'status':'NOT_RUN','pass_count':0},holdout_report={'status':'NOT_RUN','pass_count':0},provider_direct_promotion_authority=False)
    sentinel=REG/'rejected_catalog_guard.json'; write_json(sentinel,{'schema_version':1,'status':'KNOWN_GOOD_SENTINEL'}); rejected_tx=transactional_commit(sentinel,rejected)
    write_json(OUT/'mrcfile_rejected_promotion.json',rejected); write_json(OUT/'mrcfile_rejected_transaction.json',rejected_tx)
    failures=[]
    if semver_decision['status']!='ACCEPTED' or semver_tx['status']!='COMMITTED': failures.append('semver promotion')
    if cairo_decision['status']!='ACCEPTED' or cairo_tx['status']!='COMMITTED': failures.append('cairosvg promotion')
    if grammar['winner']!='hierarchical-observed-leaves': failures.append('grammar')
    if any(x['status']!='AGREEMENT' for x in holdouts): failures.append('unseen holdout')
    if rejected['status']!='REJECTED' or rejected_tx['status']!='ROLLED_BACK': failures.append('rejection rollback')
    stage={'schema_version':1,'pass_id':'PASS_11_BEHAVIORAL_RECONCILIATION','status':'PASS' if not failures else 'FAIL','failures':failures,'promotions':{'semver':semver_decision,'cairosvg':cairo_decision},'transactions':{'semver':semver_tx,'cairosvg':cairo_tx,'rejected_catalog':rejected_tx},'grammar_competition':grammar,'holdout_controls':holdouts}
    write_json(STAGE,stage); print(json.dumps({'status':stage['status'],'failures':failures},indent=2)); return 0 if not failures else 1
if __name__=='__main__': raise SystemExit(main())
