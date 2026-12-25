from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from datetime import datetime, timezone
from .database import Base

class User(Base):
    __tablename__="users"
    id=Column(Integer, primary_key=True)
    email=Column(String, unique=True, index=True, nullable=False)
    password_hash=Column(String, nullable=False)
    created_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))
    is_deleted=Column(Boolean, default=False)
    data_sharing_opt_out=Column(Boolean, default=True)

class Conversation(Base):
    __tablename__="conversations"
    id=Column(String, primary_key=True)
    user_id=Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title=Column(String, default="New chat")
    created_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))
    is_deleted=Column(Boolean, default=False)

class ChatMessage(Base):
    __tablename__="chat_messages"
    id=Column(String, primary_key=True)
    conversation_id=Column(String, ForeignKey("conversations.id"), index=True, nullable=False)
    user_id=Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    role=Column(String, nullable=False)
    content=Column(Text, nullable=False)
    created_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))

class BillingEntitlement(Base):
    __tablename__="billing_entitlements"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, index=True)
    product_id=Column(String); status=Column(String, default="NOT_CONFIGURED")
class BillingEvent(Base):
    __tablename__="billing_events"
    id=Column(Integer, primary_key=True); user_id=Column(Integer, nullable=True)
    product_id=Column(String); status=Column(String); redacted_token=Column(String); created_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))
class ApiUsageLog(Base):
    __tablename__="api_usage_logs"
    id=Column(Integer, primary_key=True); request_id=Column(String, index=True); user_hash=Column(String)
    model_used=Column(String); input_tokens=Column(String, default="UNKNOWN"); output_tokens=Column(String, default="UNKNOWN")
    estimated_cost=Column(String, default="UNKNOWN"); subscription_tier=Column(String); route=Column(String); status=Column(String)
    created_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))
class AdBannerConfig(Base):
    __tablename__="ad_banner_config"
    id=Column(Integer, primary_key=True); active=Column(Boolean, default=False); title=Column(String); image_url=Column(Text); click_url=Column(Text)
class SelfCheckResult(Base):
    __tablename__="self_check_results"
    id=Column(Integer, primary_key=True); status=Column(String); details=Column(Text); created_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))
class ErrorLog(Base):
    __tablename__="error_logs"
    id=Column(Integer, primary_key=True); operation=Column(String); component=Column(String); message=Column(Text); created_at=Column(DateTime, default=lambda: datetime.now(timezone.utc))
