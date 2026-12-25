from app.core import MEMORY, now, append_memory, write_memory
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus

def write_state_file(filename:str, content:str)->ToolResult:
    if '..' in filename or filename.startswith('/') or not filename.endswith('.md'):
        return ToolResult(status=ToolResultStatus.BLOCKED,operation='write_state_file',component='state_files',message='Invalid state file name.',failed=[filename],next_safe_step='Use a memory/*.md filename only.')
    write_memory(filename, content)
    append_memory('LAST_ACTION_LOG.md', f'\n## {now()} SUCCESS\n\nWrote memory/{filename}.')
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='write_state_file',component='state_files',message=f'Wrote memory/{filename}.',succeeded=[filename],evidence_paths=[str(MEMORY/filename)])

def append_action_log(text:str)->ToolResult:
    append_memory('LAST_ACTION_LOG.md', f'\n## {now()}\n\n{text}')
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='append_action_log',component='state_files',message='Appended action log.',succeeded=['memory/LAST_ACTION_LOG.md'],evidence_paths=[str(MEMORY/'LAST_ACTION_LOG.md')])

def update_next_action(text:str)->ToolResult:
    content=f'# NEXT_ACTION\n\nLast updated: {now()}\n\n## Next Safe Action\n\n{text}\n'
    write_memory('NEXT_ACTION.md',content)
    append_memory('LAST_ACTION_LOG.md', f'\n## {now()} SUCCESS\n\nUpdated NEXT_ACTION.md.')
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='update_next_action',component='state_files',message='Updated NEXT_ACTION.md.',succeeded=['memory/NEXT_ACTION.md'],evidence_paths=[str(MEMORY/'NEXT_ACTION.md')])
