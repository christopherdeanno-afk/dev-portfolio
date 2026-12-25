#!/usr/bin/env python3
from __future__ import annotations
import argparse
from common import ROOT, PC, REPORTS, load_json, words

def build(query: str):
    q=words(query)
    routes=load_json(PC/'SEMANTIC_ROUTES.json').get('routes',[])
    scored=[]
    for r in routes:
        hay=words(r.get('id','')+' '+' '.join(r.get('keywords',[]))+' '+' '.join(r.get('owners',[])))
        score=len(q & hay)
        if score: scored.append((score,r))
    scored.sort(key=lambda x:(-x[0],x[1]['id']))
    chosen=[r for _,r in scored[:5]]
    claims=load_json(PC/'CURRENT_TRUTH.json').get('resolved_claims',[]) if (PC/'CURRENT_TRUTH.json').exists() else []
    relevant=[]
    for c in claims:
        if q & words(c.get('subject','')+' '+c.get('text','')):
            relevant.append(c)
    lines=['# Successor Context Packet','',f'Query: **{query}**','', '## Current routes','']
    if chosen:
        for r in chosen:
            lines.append(f'### `{r["id"]}`')
            lines.append(f'- Owners: '+', '.join(f'`{x}`' for x in r.get('owners',[])))
            lines.append(f'- Keywords: '+', '.join(r.get('keywords',[])))
            lines.append('- First action: read the nearest owner `START_HERE.md`, then its README/TODO and implementation/test/evidence paths.')
            lines.append('')
    else:
        lines += ['No semantic route matched. Use scaffold/tree navigation rather than blind global grep.','']
    lines += ['## Relevant current claims','']
    if relevant:
        for c in relevant: lines.append(f'- `{c["claim_id"]}` **{c["subject"]}** — {c["text"]} (source `{c["source"]}`)')
    else: lines.append('- No registered current claim matched the query.')
    lines += ['','## Global non-negotiables','- File-tree primacy and scaffold-first ownership.','- Planned scaffold is not implementation.','- Rust ships; Python tooling does not.','- Current truth is resolved from explicit claims/authority/supersession, not guessed from pass age alone.']
    out=REPORTS/'SUCCESSOR_CONTEXT.md'; out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return out,chosen,relevant

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('query',nargs='+'); args=ap.parse_args(); q=' '.join(args.query)
    out,r,c=build(q); print('Wrote',out.relative_to(ROOT)); print('Routes:',len(r),'Claims:',len(c))
