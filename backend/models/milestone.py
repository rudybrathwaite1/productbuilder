"""Milestone models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone
import uuid


class MilestoneCreate(BaseModel):
    title: str
    target_start: str
    target_end: str
    actual_end: str = ""
    status: str = "Not Started"
    milestone_type: str = "both"  # business, it, both
    product_id: str = ""


class Milestone(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    title: str
    target_start: str
    target_end: str
    actual_end: str = ""
    status: str = "Not Started"
    milestone_type: str = "both"
    order: int = 0
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MilestoneUpdate(BaseModel):
    title: Optional[str] = None
    target_start: Optional[str] = None
    target_end: Optional[str] = None
    actual_end: Optional[str] = None
    status: Optional[str] = None
    milestone_type: Optional[str] = None
