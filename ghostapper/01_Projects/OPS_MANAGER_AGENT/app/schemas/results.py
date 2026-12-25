from pydantic import BaseModel, Field
from typing import Any
from .enums import ToolResultStatus, RiskLevel
class ToolResult(BaseModel):
    status: ToolResultStatus
    operation: str
    component: str
    message: str
    succeeded: list[str] = Field(default_factory=list)
    failed: list[str] = Field(default_factory=list)
    not_attempted: list[str] = Field(default_factory=list)
    evidence_paths: list[str] = Field(default_factory=list)
    next_safe_step: str = ''
    data: dict[str, Any] = Field(default_factory=dict)
class ToolSpec(BaseModel):
    name: str
    status: str
    safe_by_default: bool
    requires_approval: bool
    code_location: str
    notes: str = ''
