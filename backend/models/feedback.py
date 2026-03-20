"""Feedback models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone
import uuid


class FeedbackCreate(BaseModel):
    stakeholder_name: str
    role: str
    category: str
    comment: str
    product_id: str = ""


class Feedback(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    stakeholder_name: str
    role: str
    category: str
    comment: str
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    status: str = "Open"
    needs_response: bool = False


class FeedbackStatusUpdate(BaseModel):
    status: str


class FeedbackUpdate(BaseModel):
    stakeholder_name: Optional[str] = None
    role: Optional[str] = None
    category: Optional[str] = None
    comment: Optional[str] = None
    status: Optional[str] = None
    needs_response: Optional[bool] = None


class ReplyCreate(BaseModel):
    author_name: str
    comment: str


class Reply(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    feedback_id: str
    author_name: str
    comment: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
