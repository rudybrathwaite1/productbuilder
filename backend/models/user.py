"""User models."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, timezone
import uuid


class UserCreate(BaseModel):
    username: str
    password: str
    name: str
    email: str = ""
    role: str = "team_member_business"  # admin, product_manager, team_member_business, team_member_it


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    password: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    password_hash: str
    name: str
    email: str = ""
    role: str = "team_member_business"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
