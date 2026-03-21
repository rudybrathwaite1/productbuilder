"""Notification models."""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone
import uuid


class Notification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str  # recipient user ID
    type: str = "assignment"  # assignment, deadline, info
    title: str
    message: str
    product_id: str = ""
    product_name: str = ""
    link_panel: str = ""  # e.g. "tobe-enhancements", "uat", "calendar"
    is_read: bool = False
    metadata: dict = Field(default_factory=dict)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
