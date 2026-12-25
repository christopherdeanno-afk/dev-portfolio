from __future__ import annotations
import shutil, os
from pathlib import Path
from app.core import ROOT, now, append_memory
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus
SAFE_DIRS=['memory','playbooks','update_packets','indexes','sqlite','logs','config']; EXCLUDE_NAMES={'human_secrets_dropbox','local_auth.env'}
def ignore(dir, names): return [n for n in names if n in EXCLUDE_NAMES or n.endswith(('.pem','.key','.token')) or n.startswith('.env')]
def make_visible_backup(reason:str='manual')->ToolResult:
    ts=now().replace(':','-'); dest=ROOT/'backups'/'visible_backups'/f'{ts}_{reason.replace(" ","_")[:40]}'; dest.mkdir(parents=True,exist_ok=True); copied=[]
    try:
        for d in SAFE_DIRS:
            src=ROOT/d
            if src.exists(): shutil.copytree(src,dest/d,ignore=ignore,dirs_exist_ok=True); copied.append(d)
        files=sum(len(f) for _,_,f in os.walk(dest))
        manifest=f'# BACKUP_MANIFEST\n\nCreated: {now()}\nReason: {reason}\nSource folders: {copied}\nDestination: {dest}\nFiles count: {files}\nCreated by: OPS_MANAGER_AGENT\nRelated action: make_visible_backup\nRestore notes: Copy folders back into OPS_MANAGER_ROOT after stopping the app. Raw secrets excluded by default.\n'
        (dest/'BACKUP_MANIFEST.md').write_text(manifest,encoding='utf-8'); append_memory('LAST_ACTION_LOG.md',f'\n## {now()} SUCCESS\n\nVisible backup created: {dest}\nRaw secrets excluded by default.')
        return ToolResult(status=ToolResultStatus.SUCCESS,operation='make_visible_backup',component='backups',message='Visible backup created. Raw secrets excluded by default.',succeeded=copied,evidence_paths=[str(dest/'BACKUP_MANIFEST.md')],data={'backup_path':str(dest),'files_count':files})
    except Exception as e:
        return ToolResult(status=ToolResultStatus.FAILED,operation='make_visible_backup',component='backups',message=str(e),failed=[str(dest)],next_safe_step='Check disk space and permissions.')

def restore_backup_report(backup_path: str) -> ToolResult:
    """Read a visible backup manifest and produce a restore report. Does not restore files."""
    try:
        target = Path(backup_path).expanduser()
        if not target.is_absolute():
            target = (ROOT / backup_path).resolve()
        else:
            target = target.resolve()
        allowed = (ROOT / 'backups' / 'visible_backups').resolve()
        if not str(target).startswith(str(allowed)):
            return ToolResult(status=ToolResultStatus.BLOCKED, operation='restore_backup_report', component='backups', message='Blocked: restore reports only read backups under backups/visible_backups.', not_attempted=[str(target)], next_safe_step='Choose a visible backup folder under backups/visible_backups.')
        manifest = target / 'BACKUP_MANIFEST.md'
        if not manifest.exists():
            return ToolResult(status=ToolResultStatus.FAILED, operation='restore_backup_report', component='backups', message='Backup manifest not found.', failed=[str(manifest)], next_safe_step='Pick a backup folder containing BACKUP_MANIFEST.md.')
        ts = now()
        report_dir = ROOT / 'backups' / 'restore_tests'
        report_dir.mkdir(parents=True, exist_ok=True)
        files_count = sum(len(files) for _, _, files in os.walk(target))
        report = report_dir / f"{ts.replace(':','-')}_restore_report.md"
        report.write_text(f"# RESTORE_BACKUP_REPORT\n\nCreated: {ts}\nBackup path: {target}\nManifest: {manifest}\nFiles found: {files_count}\n\n## Manifest contents\n\n```text\n{manifest.read_text(encoding='utf-8', errors='ignore')}\n```\n\n## Important\n\nThis report did not restore, overwrite, delete, or move anything. It only inspected the backup.\n\n## Next safe step\n\nStop the app, make a fresh backup of the current folder, then copy desired folders back manually or through a separately approved restore workflow.\n", encoding='utf-8')
        append_memory('LAST_ACTION_LOG.md', f'\n## {ts} SUCCESS\n\nRestore backup report generated for {target}. No files restored. Evidence: {report}\n')
        return ToolResult(status=ToolResultStatus.SUCCESS, operation='restore_backup_report', component='backups', message='Restore report generated. No files were changed.', succeeded=[str(target)], evidence_paths=[str(report), str(manifest)], data={'backup_path': str(target), 'files_count': files_count}, next_safe_step='Review the restore report before any approved restore action.')
    except Exception as e:
        return ToolResult(status=ToolResultStatus.FAILED, operation='restore_backup_report', component='backups', message=str(e), failed=[backup_path], next_safe_step='Check backup path and permissions.')
