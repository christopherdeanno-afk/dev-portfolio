from __future__ import annotations

from app.core import MEMORY, now, append_memory
from app.schemas.enums import ToolResultStatus
from app.schemas.results import ToolResult
from app.service_catalog import external_state_map, external_state_reader_tools
from app.tools.remote import list_remote_targets, remote_target_registry_status


def read_external_state(tool_name: str) -> ToolResult:
    state_files = external_state_map()
    file = state_files.get(tool_name)
    if not file:
        return ToolResult(
            status=ToolResultStatus.NOT_IMPLEMENTED,
            operation=tool_name,
            component="external_state",
            message="No state reader exists for this tool name.",
            not_attempted=[tool_name],
            data={"available_tools": external_state_reader_tools()},
            next_safe_step="Pick one of the available reader tools or add a service entry in config/service_catalog.yaml.",
        )
    path = MEMORY / file
    if not path.exists():
        return ToolResult(
            status=ToolResultStatus.FAILED,
            operation=tool_name,
            component="external_state",
            message=f"Required state file missing: memory/{file}",
            failed=[file],
            next_safe_step="Run self-check to recreate missing memory files.",
        )
    text = path.read_text(encoding="utf-8", errors="ignore")
    append_memory("LAST_ACTION_LOG.md", f"\n## {now()} SUCCESS\n\nRead external service state with {tool_name}. Source: memory/{file}\n")
    return ToolResult(
        status=ToolResultStatus.SUCCESS,
        operation=tool_name,
        component="external_state",
        message=f"Read memory/{file}. This is a state-file reader, not a live API integration.",
        succeeded=[file],
        evidence_paths=[str(path)],
        next_safe_step="If live verification is needed, configure an API/SSH integration or manually verify dashboard values.",
        data={"file": file, "content": text},
    )


def remote_target_lookup(name: str = "") -> ToolResult:
    registry = remote_target_registry_status()
    if not name:
        return registry
    requested = name.strip().lower()
    matches = [t.to_dict() for t in list_remote_targets() if requested in {t.name.lower(), t.ssh_target.lower()}]
    if not matches:
        return ToolResult(
            status=ToolResultStatus.WARNING,
            operation="remote_target_lookup",
            component="external_state",
            message="REMOTE_ACCESS_INDEX.md exists but no parseable exact target match was found.",
            evidence_paths=[str(MEMORY / "REMOTE_ACCESS_INDEX.md")],
            data={"requested": name, "configured_targets": registry.data.get("targets", [])},
            next_safe_step="Add the target as a parseable Markdown table row or key/value block in REMOTE_ACCESS_INDEX.md.",
        )
    return ToolResult(
        status=ToolResultStatus.SUCCESS,
        operation="remote_target_lookup",
        component="external_state",
        message="Found configured remote target. This proves the target is recorded, not that SSH credentials/network work.",
        succeeded=[m["name"] for m in matches],
        evidence_paths=[str(MEMORY / "REMOTE_ACCESS_INDEX.md")],
        data={"matches": matches},
        next_safe_step="Use read-only SSH inspection first; update state files from transcript evidence.",
    )
