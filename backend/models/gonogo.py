"""Go/No-Go models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone
import uuid


class GoNoGoVoteCreate(BaseModel):
    stakeholder_id: str
    stakeholder_name: str
    vote: str
    comment: str = ""
    product_id: str = ""


class GoNoGoVote(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    stakeholder_id: str
    stakeholder_name: str
    vote: str
    comment: str = ""
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class GoNoGoVoteUpdate(BaseModel):
    vote: Optional[str] = None
    comment: Optional[str] = None
