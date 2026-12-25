from pydantic import BaseModel, EmailStr, Field
from typing import Any, Optional, Literal

StatusCode = Literal["SUCCESS","WARNING","FAILED","BLOCKED","NEEDS_APPROVAL","NOT_CONFIGURED","NOT_IMPLEMENTED","FAILED_SELF_TEST","ACTIVE","READ_ONLY","APPROVAL_REQUIRED","DISABLED_FOR_SAFETY"]

class StructuredResult(BaseModel):
    status: StatusCode
    operation: str
    component: str
    message: str
    succeeded: list[str] = Field(default_factory=list)
    failed: list[str] = Field(default_factory=list)
    not_attempted: list[str] = Field(default_factory=list)
    evidence_path: Optional[str] = None
    next_step: Optional[str] = None
    data: dict[str, Any] = Field(default_factory=dict)

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=256)

class LoginRequest(RegisterRequest): pass

class AuthResponse(BaseModel):
    token: str
    user_id: int
    status: str = "SUCCESS"

class ConversationCreateRequest(BaseModel):
    title: str = "New chat"

class ConversationRenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=120)

class ConversationOut(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str

class MessageOut(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    created_at: str

class ChatRequest(BaseModel):
    conversation_id: str
    user_message: str = Field(min_length=1, max_length=12000)
    recent_local_context: list[dict[str, str]] = Field(default_factory=list)
    client_app_version: str = "unknown"
    subscription_tier: str = "unknown"
    ads_enabled: bool = True
    data_sharing_opt_out: bool = True

class ChatResponse(BaseModel):
    assistant_message: str
    model_used: str
    usage: dict[str, Any]
    request_id: str
    conversation_id: str
    safety: StructuredResult
    server_timestamp: str

class BillingVerifyRequest(BaseModel):
    product_id: str
    purchase_token: str
    package_name: str
    product_type: str

class AdBanner(BaseModel):
    active: bool = False
    status: str = "NOT_CONFIGURED"
    title: Optional[str] = None
    image_url: Optional[str] = None
    click_url: Optional[str] = None
