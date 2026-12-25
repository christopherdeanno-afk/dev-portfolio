#!/usr/bin/env python3
from __future__ import annotations
from collections import defaultdict
from common import ROOT, PC, AUTHORITY_RANK, load_json, write_json


def compile_truth() -> tuple[dict, list[str]]:
    reg = load_json(PC/'CLAIM_REGISTRY.json')
    claims = list(reg.get('claims', []))
    issues=[]
    by_subject=defaultdict(list)
    for c in claims:
        if c.get('temporal_state') == 'current':
            by_subject[str(c.get('subject',''))].append(c)
    resolved=[]
    for subject, group in sorted(by_subject.items()):
        if not subject:
            issues.append('blank subject on current claim')
            continue
        ranked=sorted(group, key=lambda c:(AUTHORITY_RANK.get(str(c.get('authority')),0), int(c.get('effective_pass',0))), reverse=True)
        if len(ranked)>1:
            a=ranked[0]; b=ranked[1]
            ar=AUTHORITY_RANK.get(str(a.get('authority')),0); br=AUTHORITY_RANK.get(str(b.get('authority')),0)
            if ar == br and a.get('text') != b.get('text'):
                issues.append(f'conflicting current claims for {subject}: {a.get("claim_id")} vs {b.get("claim_id")}')
                continue
        resolved.append(ranked[0])
    data={'schema_version':1,'project_state':'bootstrap' if not resolved else 'current','resolved_claims':resolved,'issues':issues}
    write_json(PC/'CURRENT_TRUTH.json', data)
    groups=defaultdict(list)
    for c in resolved:
        prefix=str(c['subject']).split('.',1)[0]
        groups[prefix].append(c)
    lines=['# Current Truth','', '> Deterministic projection from `CLAIM_REGISTRY.json`. This file is generated; source claims and owner documents remain authoritative.','']
    if issues:
        lines += ['## CONFLICTS — FAIL CLOSED',''] + [f'- {x}' for x in issues] + ['']
    for group in sorted(groups):
        lines += [f'## {group.replace("_"," ").title()}','']
        for c in sorted(groups[group], key=lambda x:x['subject']):
            lines.append(f'- **{c["subject"]}** — {c["text"]}')
            lines.append(f'  - Claim: `{c["claim_id"]}` | authority: `{c["authority"]}` | effective pass: `{c.get("effective_pass",0)}` | source: `{c["source"]}`')
            for nc in c.get('non_claims',[]):
                lines.append(f'  - Non-claim: {nc}')
        lines.append('')
    (PC/'CURRENT_TRUTH.md').write_text('\n'.join(lines).rstrip()+'\n', encoding='utf-8')
    return data, issues

if __name__=='__main__':
    data, issues=compile_truth()
    print(f'Current claims: {len(data["resolved_claims"])}')
    print(f'Conflicts: {len(issues)}')
    raise SystemExit(1 if issues else 0)
