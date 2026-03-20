"""Pain Point models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime, timezone
import uuid


class PainPointCreate(BaseModel):
    title: str
    description: str
    product_id: str = ""
    due_date: str = ""
    assigned_to: List[str] = Field(default_factory=list)


class PainPoint(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    title: str
    description: str
    status: str = "Solution Out of Scope"
    order: int = 0
    due_date: str = ""
    assigned_to: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class PainPointUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    due_date: Optional[str] = None
    assigned_to: Optional[List[str]] = None
