"""Requirement models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime, timezone
import uuid


class RequirementCreate(BaseModel):
    title: str
    description: str = ""
    priority: str = "P1"
    assigned_to: List[str] = Field(default_factory=list)
    product_id: str = ""
    due_date: str = ""


class Requirement(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    req_number: int = 0
    order: int = 0
    title: str
    description: str = ""
    priority: str = "P1"
    status: str = "Not Started"
    blocked_reason: str = ""
    assigned_to: List[str] = Field(default_factory=list)
    due_date: str = ""
    approved: bool = False
    approved_by: str = ""
    approved_at: str = ""
    images: List[dict] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class RequirementUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    blocked_reason: Optional[str] = None
    assigned_to: Optional[List[str]] = None
    due_date: Optional[str] = None
    order: Optional[int] = None
    req_number: Optional[int] = None
    approved: Optional[bool] = None
    approved_by: Optional[str] = None
    approved_at: Optional[str] = None
    images: Optional[List[dict]] = None


class RequirementCommentCreate(BaseModel):
    author_name: str
    comment: str


class RequirementComment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    requirement_id: str
    author_name: str
    comment: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
