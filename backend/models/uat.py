"""UAT models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime, timezone
import uuid


class UATItemCreate(BaseModel):
    title: str
    description: str = ""
    what_testing: str = ""
    how_to_test: str = ""
    expected_result: str = ""
    priority: str = "P1"
    assigned_to: List[str] = Field(default_factory=list)
    product_id: str = ""
    due_date: str = ""


class UATItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    uat_number: int = 0
    title: str
    description: str = ""
    what_testing: str = ""
    how_to_test: str = ""
    expected_result: str = ""
    priority: str = "P1"
    status: str = "Not Started"
    order: int = 0
    assigned_to: List[str] = Field(default_factory=list)
    due_date: str = ""
    tester_name: str = ""
    tested_at: str = ""
    images: List[dict] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class UATItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    what_testing: Optional[str] = None
    how_to_test: Optional[str] = None
    expected_result: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    order: Optional[int] = None
    uat_number: Optional[int] = None
    assigned_to: Optional[List[str]] = None
    due_date: Optional[str] = None
    tester_name: Optional[str] = None
    tested_at: Optional[str] = None
    images: Optional[List[dict]] = None
