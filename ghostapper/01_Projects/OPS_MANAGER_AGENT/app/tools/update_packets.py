from __future__ import annotations
import uuid, re
from app.core import ROOT, now, append_memory, write_memory, db
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus
REQUIRED=['Project:','Date/time:','Worker/tool:','## What Changed','## Files/Folders Touched','## Next Safe Action']
def ingest_update_packet(text:str)->ToolResult:
    missing=[x for x in REQUIRED if x not in text]; packet_id=str(uuid.uuid4())
    folder='rejected' if missing else 'processed'; dest=ROOT/'update_packets'/folder/f'{now().replace(":","-")}_{packet_id}.md'; dest.write_text(text,encoding='utf-8')
    if missing:
        append_memory('LAST_ACTION_LOG.md',f'\n## {now()} FAILED\n\nRejected update packet {dest}. Missing fields: {missing}')
        return ToolResult(status=ToolResultStatus.FAILED,operation='ingest_update_packet',component='update_packets',message='Update packet rejected. Missing required fields.',failed=missing,evidence_paths=[str(dest)],next_safe_step='Fix packet format and resubmit.')
    next_match=re.search(r'## Next Safe Action\s*(.*?)(\n## |\Z)',text,re.S); next_action=(next_match.group(1).strip() if next_match else 'Review processed update packet.')
    append_memory('LAST_ACTION_LOG.md',f'\n## {now()} SUCCESS\n\nProcessed update packet {dest}.\n\nSummary source: UPDATE PACKET.\n')
    write_memory('NEXT_ACTION.md',f'# NEXT_ACTION\n\nLast updated: {now()}\n\n## Next Safe Action\n\n{next_action}\n\nSource: {dest}\n')
    append_memory('CURRENT_STATE.md',f'\n## Update Packet Processed {now()}\n\nSource: {dest}\n\nReview packet for changed state.\n')
    conn=db(); conn.execute('INSERT OR REPLACE INTO update_packets(id, packet_path, status, processed_at, summary) VALUES(?,?,?,?,?)',(packet_id,str(dest),'processed',now(),'Processed from UI/intake')); conn.commit(); conn.close()
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='ingest_update_packet',component='update_packets',message='Update packet processed and visible state updated.',succeeded=[str(dest),'memory/LAST_ACTION_LOG.md','memory/NEXT_ACTION.md'],evidence_paths=[str(dest),str(ROOT/'memory/NEXT_ACTION.md')])
