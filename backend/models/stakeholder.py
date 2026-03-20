"""Stakeholder models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone
import uuid


class StakeholderCreate(BaseModel):
    name: str
    position: str = ""
    type: str = "business"
    product_id: str = ""


class Stakeholder(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    name: str
    position: str = ""
    type: str = "business"
    order: int = 0
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class StakeholderUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None
    type: Optional[str] = None
    order: Optional[int] = None


# Global Stakeholder (Admin Directory)
class GlobalStakeholderCreate(BaseModel):
    name: str
    position: str = ""
    type: str = "business"  # business or it
    email: str = ""


class GlobalStakeholder(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    position: str = ""
    type: str = "business"
    email: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class GlobalStakeholderUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None
    type: Optional[str] = None
    email: Optional[str] = None
