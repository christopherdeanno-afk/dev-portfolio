#!/usr/bin/env python3
from __future__ import annotations
import argparse, datetime as dt
from common import PC, REPORTS, write_json
from context_packet import build
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('pass_number',type=int); ap.add_argument('goal',nargs='+'); args=ap.parse_args(); goal=' '.join(args.goal)
    data={'pass':args.pass_number,'goal':goal,'status':'active','started_utc':dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()}
    write_json(PC/'CURRENT_PASS.json',data)
    out,_,_=build(goal)
    dest=REPORTS/f'PASS_{args.pass_number:03d}_START_CONTEXT.md'; dest.write_text(out.read_text(encoding='utf-8'),encoding='utf-8')
    print('Initialized pass',args.pass_number,'Goal:',goal); print('Context:',dest)
